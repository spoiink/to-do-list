import httpx
from fastapi import HTTPException, UploadFile, status


from app.config import MEDIA_API_KEY, MEDIA_SERVICE_URL


_client = httpx.Client(
    base_url=MEDIA_SERVICE_URL,
    headers={"X-API-Key": MEDIA_API_KEY},
    timeout=10.0,
)


def upload_image(file: UploadFile) -> str:
    try:
        response = _client.post(
            "/files",
            files={"file": (file.filename, file.file, file.content_type)},
        )
    except httpx.RequestError:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Сервис картинок недоступен"
            )
   
    if response.status_code in (413, 415):
        raise HTTPException(
            response.status_code,
            response.json()["detail"],
        )
    if response.status_code != 201:
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY,
            "Сервис картинок вернул ошибку",
        )
    return response.json()["url"]


def delete_image(url: str) -> None:
    file_id = url.rsplit("/", 1)[-1].removesuffix(".webp")
    try:
        _client.delete(f"/files/{file_id}")
    except httpx.RequestError:
        pass   # старый файл не удалился — не беда, аватар уже заменён