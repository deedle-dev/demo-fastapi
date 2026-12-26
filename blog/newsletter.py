from fastapi import APIRouter

# The newsletter.
router = APIRouter(prefix="/newsletter")


@router.get("/{issue_id}")
def issue(issue_id: int):
    return {"issue": issue_id}
