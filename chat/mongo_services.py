# chat/mongo_service.py
from datetime import datetime
from bson import ObjectId
from pymongo import MongoClient, ASCENDING, DESCENDING
from django.conf import settings
from django.utils import timezone

# ===== 1) Kết nối =====
MONGO_URI = getattr(settings, "MONGO_URI", "mongodb://localhost:27017")
MONGO_DB  = getattr(settings, "MONGO_DB",  "pychat")

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]
col = db["messages"]

# Index hữu ích
col.create_index([("receiver", ASCENDING), ("created_at", DESCENDING)])
col.create_index([("sender", ASCENDING), ("receiver", ASCENDING), ("created_at", DESCENDING)])

def _now_local():
    now = timezone.localtime()
    return now, now.strftime("%H:%M"), now.strftime("%d/%m/%Y")

def _normalize(doc):
    """Map về format mà template của bạn đang dùng."""
    # đã có sẵn timestamp & date_only khi lưu; fallback nếu thiếu
    ts = doc.get("timestamp")
    d  = doc.get("date_only")
    if not ts or not d:
        _, ts, d = _now_local()
    file_info = doc.get("file")
    if file_info and isinstance(file_info, dict):
        # chuẩn hóa trường type cho template
        name = file_info.get("name") or ""
        url  = file_info.get("url") or ""
        ext  = (name or url).lower().rsplit(".", 1)[-1] if ("." in (name or url)) else ""
        file_info.setdefault("type", f".{ext}" if ext else "")
    return {
        "id": str(doc.get("_id")),
        "sender": doc.get("sender"),
        "receiver": doc.get("receiver"),
        "content": doc.get("content", ""),
        "file": file_info,
        "timestamp": ts,
        "date_only": d,
        "is_recalled": bool(doc.get("is_recalled", False)),
    }

# ===== 2) Lấy tin nhắn =====
def get_messages(user_username: str, peer: str, limit: int = 500):
    """
    - peer bắt đầu bằng 'group_' => chỉ lấy theo receiver = peer
    - ngược lại => chat 1–1: lấy theo (sender=user,receiver=peer) hoặc (sender=peer,receiver=user)
    Trả về list đã normalize theo thứ tự tăng dần thời gian.
    """
    if peer.startswith("group_"):
        q = {"receiver": peer}
    else:
        q = {"$or": [
            {"sender": user_username, "receiver": peer},
            {"sender": peer,          "receiver": user_username},
        ]}
    cur = col.find(q).sort("created_at", ASCENDING).limit(limit)
    return [_normalize(d) for d in cur]

# ===== 3) Lưu tin nhắn =====
def save_message(sender: str, receiver: str, content: str, msg_id: str | None = None):
    now, ts, d = _now_local()
    if msg_id:
        # update lại nội dung nếu cần (ví dụ recall/sửa…)
        col.update_one({"_id": ObjectId(msg_id)}, {
            "$set": {
                "content": content,
                "is_recalled": False,
                "timestamp": ts,
                "date_only": d,
            }
        })
        return ObjectId(msg_id)

    doc = {
        "sender": sender,
        "receiver": receiver,      # *** khóa phòng/đối tác duy nhất ***
        "content": content or "",
        "file": None,
        "is_recalled": False,
        "created_at": now,
        "timestamp": ts,
        "date_only": d,
    }
    ins = col.insert_one(doc)
    return ins.inserted_id

def save_file_message(sender: str, receiver: str, file_url: str,
                      file_name: str = "", file_size: int = 0, msg_id: str | None = None):
    now, ts, d = _now_local()
    file_payload = {
        "url": file_url,
        "name": file_name or "",
        "size": file_size or 0,
    }
    if msg_id:
        col.update_one({"_id": ObjectId(msg_id)}, {
            "$set": {
                "file": file_payload,
                "is_recalled": False,
                "timestamp": ts,
                "date_only": d,
            }
        })
        return ObjectId(msg_id)

    doc = {
        "sender": sender,
        "receiver": receiver,
        "content": "",
        "file": file_payload,
        "is_recalled": False,
        "created_at": now,
        "timestamp": ts,
        "date_only": d,
    }
    ins = col.insert_one(doc)
    return ins.inserted_id

# ===== 4) Thu hồi =====
def recall_message_in_mongo(message_id: str, requester_username: str) -> bool:
    doc = col.find_one({"_id": ObjectId(message_id)})
    if not doc or doc.get("sender") != requester_username:
        return False
    col.update_one({"_id": ObjectId(message_id)}, {
        "$set": {"is_recalled": True, "content": "Tin nhắn đã bị thu hồi", "file": None}
    })
    return True

# ===== 5) Xoá đoạn chat =====
def clear_chat(user_username: str, peer: str):
    if peer.startswith("group_"):
        col.delete_many({"receiver": peer})
    else:
        col.delete_many({"$or": [
            {"sender": user_username, "receiver": peer},
            {"sender": peer,          "receiver": user_username},
        ]})

# ===== 6) Tiện ích khác (nếu bạn có dùng) =====
def get_all_conversations(user_username: str):
    """Liệt kê các receiver mà user có liên quan (hữu ích cho sidebar)."""
    recvs = set()
    for d in col.find({"$or": [{"sender": user_username}, {"receiver": user_username}]},
                      {"receiver": 1}):
        recvs.add(d.get("receiver"))
    return list(sorted(recvs))
