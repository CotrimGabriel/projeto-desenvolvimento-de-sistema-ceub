from pydantic import BaseModel


class ErroResposta(BaseModel):
    detail: str
