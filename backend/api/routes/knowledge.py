from fastapi import APIRouter

router = APIRouter()


@router.get("/knowledge")
def get_knowledge():

    return {
        "suppliers": 0,
        "documents": 0,
        "products": 0,
        "offers": 0,
        "contacts": 0,
    }