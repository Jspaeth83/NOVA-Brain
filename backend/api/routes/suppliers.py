from fastapi import APIRouter

router = APIRouter()


@router.get("/suppliers")
def get_suppliers():

    return []