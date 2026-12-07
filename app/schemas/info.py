from pydantic import BaseModel


class InfoResponse(BaseModel):
    project: str
    name: str
    description: str
    version: str
    rag_enabled: bool
    supported_languages: list[str]
