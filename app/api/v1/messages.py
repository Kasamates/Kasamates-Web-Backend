from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import Dict, List
from app.core.database import get_db
from app.core.security import get_current_user, decode_token
from app.core.config import settings
from app.models.user import User
from app.models.message import Message
from app.schemas.message import SendMessageRequest, MessageOut, ConversationOut

router = APIRouter(prefix="/messages", tags=["Messaging"])

_connections: Dict[int, WebSocket] = {}


@router.post("/send", response_model=MessageOut)
def send_message(
    body: SendMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.can_send_message:
        raise HTTPException(
            status_code=402,
            detail=f"Free plan limit of {settings.FREE_MESSAGE_LIMIT} messages reached. Upgrade to premium.",
        )
    receiver = db.query(User).filter(User.id == body.receiver_id, User.is_active == True).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Recipient not found")
    if body.receiver_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot message yourself")

    msg = Message(
        sender_id=current_user.id,
        receiver_id=body.receiver_id,
        content=body.content.strip(),
    )
    db.add(msg)
    current_user.messages_sent += 1
    db.commit()
    db.refresh(msg)

    return MessageOut(
        id=msg.id,
        sender_id=msg.sender_id,
        receiver_id=msg.receiver_id,
        content=msg.content,
        is_read=msg.is_read,
        created_at=msg.created_at,
        sender_name=current_user.name,
    )


@router.get("/conversations", response_model=List[ConversationOut])
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Fetch all messages involving current user, most recent first
    all_msgs = (
        db.query(Message)
        .filter(or_(
            Message.sender_id == current_user.id,
            Message.receiver_id == current_user.id,
        ))
        .order_by(Message.created_at.desc())
        .all()
    )

    # Build a dict of other_user_id → most recent message
    seen: dict[int, Message] = {}
    for msg in all_msgs:
        other_id = msg.receiver_id if msg.sender_id == current_user.id else msg.sender_id
        if other_id not in seen:
            seen[other_id] = msg

    conversations = []
    for other_id, last_msg in seen.items():
        other_user = db.query(User).filter(User.id == other_id).first()
        if not other_user:
            continue
        unread = db.query(func.count(Message.id)).filter(
            Message.sender_id == other_id,
            Message.receiver_id == current_user.id,
            Message.is_read == False,
        ).scalar() or 0
        conversations.append(ConversationOut(
            other_user_id=other_id,
            other_user_name=other_user.name,
            other_user_photo=other_user.profile_photo_url,
            last_message=last_msg.content,
            last_time=last_msg.created_at,
            unread_count=unread,
        ))
    return conversations


@router.get("/conversation/{other_user_id}", response_model=List[MessageOut])
def get_conversation(
    other_user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Message, User)
        .join(User, User.id == Message.sender_id)
        .filter(or_(
            and_(Message.sender_id == current_user.id, Message.receiver_id == other_user_id),
            and_(Message.sender_id == other_user_id, Message.receiver_id == current_user.id),
        ))
        .order_by(Message.created_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    # Mark incoming messages as read
    db.query(Message).filter(
        Message.sender_id == other_user_id,
        Message.receiver_id == current_user.id,
        Message.is_read == False,
    ).update({"is_read": True})
    db.commit()

    return [
        MessageOut(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            content=msg.content,
            is_read=msg.is_read,
            created_at=msg.created_at,
            sender_name=sender.name,
        )
        for msg, sender in rows
    ]


@router.websocket("/ws/{token}")
async def websocket_endpoint(websocket: WebSocket, token: str):
    try:
        payload = decode_token(token)
        user_id = int(payload["sub"])
    except Exception:
        await websocket.close(code=4001)
        return

    await websocket.accept()
    _connections[user_id] = websocket

    db = next(get_db())
    try:
        while True:
            data = await websocket.receive_json()
            receiver_id = data.get("receiver_id")
            content = (data.get("content") or "").strip()
            if not receiver_id or not content:
                continue

            user = db.query(User).filter(User.id == user_id).first()
            if not user or not user.can_send_message:
                await websocket.send_json({"error": "Message limit reached. Upgrade to premium."})
                continue

            msg = Message(sender_id=user_id, receiver_id=receiver_id, content=content)
            db.add(msg)
            user.messages_sent += 1
            db.commit()
            db.refresh(msg)

            payload_out = {
                "id": msg.id,
                "sender_id": user_id,
                "receiver_id": receiver_id,
                "content": content,
                "created_at": msg.created_at.isoformat(),
            }
            await websocket.send_json(payload_out)

            if receiver_id in _connections:
                try:
                    await _connections[receiver_id].send_json(payload_out)
                except Exception:
                    _connections.pop(receiver_id, None)
    except WebSocketDisconnect:
        _connections.pop(user_id, None)
    finally:
        db.close()
