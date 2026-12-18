from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.database import client, tutor_progress_col

router = APIRouter(prefix="/tutor", tags=["Sanskrit Tutor"])

PHASE_BADGE_CATALOG = {
    1: ("lipi_initiate", "Lipi Initiate", "लिपिप्रारम्भः"),
    2: ("akshara_seeker", "Akshara Seeker", "अक्षरसाधकः"),
    3: ("pada_builder", "Pada Builder", "पदनिर्माता"),
    4: ("vakya_speaker", "Vākya Speaker", "वाक्यवक्ता"),
    5: ("vibhakti_navigator", "Vibhakti Navigator", "विभक्तिज्ञः"),
    6: ("sandhi_breaker", "Sandhi Breaker", "सन्धिभेत्ता"),
    7: ("katha_reader", "Katha Reader", "कथापाठकः"),
    8: ("grantha_scholar", "Grantha Scholar", "शास्त्रनिपुणः"),
}


class QuizCompletionPayload(BaseModel):
    user_email: str
    user_name: str = "Learner"
    phase: int = Field(ge=1, le=8)
    score: int = Field(ge=0)
    total_questions: int = Field(ge=1)
    badge_id: str | None = None
    badge_title: str | None = None
    badge_sanskrit: str | None = None


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _default_progress_doc(email: str, name: str) -> dict:
    return {
        "user_email": email,
        "user_name": name.strip() or "Learner",
        "current_phase": 1,
        "completed_phases": [],
        "xp": 0,
        "streak_days": 1,
        "last_active_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "quiz_scores": {},
        "badges": [],
        "certificate": {
            "issued": False,
            "certificate_id": None,
            "issued_date": None,
        },
    }


@router.get("/db-status")
async def check_db_status():
    try:
        await client.admin.command("ping")
        return {"status": "connected", "database": "MongoDB Atlas (granthasetu_db)"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"MongoDB connection failed: {exc}")


@router.get("/progress/{user_email}")
async def get_tutor_progress(user_email: str, user_name: str = "Learner"):
    norm_email = _normalize_email(user_email)
    doc = await tutor_progress_col.find_one({"user_email": norm_email}, {"_id": 0})
    if not doc:
        doc = _default_progress_doc(norm_email, user_name)
        await tutor_progress_col.insert_one(doc.copy())
        return doc

    # Auto-repair legacy documents if user progressed past earlier phases or finished all 8
    completed = set(doc.get("completed_phases", []))
    current_phase = int(doc.get("current_phase", 1))
    repaired = False

    if current_phase > 1:
        for p_num in range(1, current_phase):
            if p_num not in completed:
                completed.add(p_num)
                repaired = True

    cert = doc.get("certificate") or {"issued": False, "certificate_id": None, "issued_date": None}
    if len(completed) >= 8 and not cert.get("certificate_id"):
        cert = {
            "issued": True,
            "certificate_id": f"GS-SKT-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}",
            "issued_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }
        repaired = True

    if repaired:
        doc["completed_phases"] = sorted(list(completed))
        doc["current_phase"] = min(8, max(current_phase, len(completed) + 1))
        doc["certificate"] = cert
        await tutor_progress_col.update_one(
            {"user_email": norm_email},
            {
                "$set": {
                    "completed_phases": doc["completed_phases"],
                    "current_phase": doc["current_phase"],
                    "certificate": cert,
                }
            },
        )

    return doc


@router.post("/complete-phase")
async def complete_phase(payload: QuizCompletionPayload):
    if (payload.score / max(payload.total_questions, 1)) < 0.8:
        raise HTTPException(status_code=400, detail="Score below 80% threshold to unlock next phase.")

    norm_email = _normalize_email(payload.user_email)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    now_iso = datetime.now(timezone.utc).isoformat()

    doc = await tutor_progress_col.find_one({"user_email": norm_email}, {"_id": 0})
    if not doc:
        doc = _default_progress_doc(norm_email, payload.user_name)

    completed = set(doc.get("completed_phases", []))
    is_new_completion = payload.phase not in completed

    # Guarantee sequential integrity (1..payload.phase marked completed)
    for p_num in range(1, payload.phase + 1):
        completed.add(p_num)

    xp_gain = (100 if is_new_completion else 20) + (payload.score * 10)
    new_xp = int(doc.get("xp", 0)) + xp_gain
    next_phase = min(8, max(int(doc.get("current_phase", 1)), payload.phase + 1))

    streak = int(doc.get("streak_days", 1))
    if doc.get("last_active_date") != today_str:
        streak += 1

    # Sync badges for all completed phases without duplicates
    badges_by_phase = {b["phase"]: b for b in doc.get("badges", []) if "phase" in b}
    badges_by_phase[payload.phase] = {
        "phase": payload.phase,
        "id": payload.badge_id,
        "title": payload.badge_title,
        "sanskrit_title": payload.badge_sanskrit,
        "earned_at": badges_by_phase.get(payload.phase, {}).get("earned_at", now_iso),
    }
    for p_num in completed:
        if p_num not in badges_by_phase and p_num in PHASE_BADGE_CATALOG:
            b_id, b_title, b_skt = PHASE_BADGE_CATALOG[p_num]
            badges_by_phase[p_num] = {
                "phase": p_num,
                "id": b_id,
                "title": b_title,
                "sanskrit_title": b_skt,
                "earned_at": now_iso,
            }
    sorted_badges = [badges_by_phase[k] for k in sorted(badges_by_phase.keys())]

    quiz_scores = dict(doc.get("quiz_scores", {}))
    quiz_scores[str(payload.phase)] = max(int(quiz_scores.get(str(payload.phase), 0)), payload.score)

    certificate = doc.get("certificate") or {"issued": False, "certificate_id": None, "issued_date": None}
    if len(completed) >= 8 and not certificate.get("certificate_id"):
        certificate = {
            "issued": True,
            "certificate_id": f"GS-SKT-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}",
            "issued_date": today_str,
        }

    updated_fields = {
        "user_email": norm_email,
        "user_name": payload.user_name.strip() or doc.get("user_name", "Learner"),
        "current_phase": next_phase,
        "completed_phases": sorted(list(completed)),
        "xp": new_xp,
        "streak_days": streak,
        "last_active_date": today_str,
        "quiz_scores": quiz_scores,
        "badges": sorted_badges,
        "certificate": certificate,
    }

    await tutor_progress_col.update_one(
        {"user_email": norm_email},
        {"$set": updated_fields},
        upsert=True,
    )

    return updated_fields


@router.get("/verify-certificate/{certificate_id}")
async def verify_certificate(certificate_id: str):
    doc = await tutor_progress_col.find_one(
        {"certificate.certificate_id": certificate_id.strip().upper()},
        {"_id": 0, "user_name": 1, "xp": 1, "certificate": 1, "completed_phases": 1},
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Certificate ID not found")
    return doc