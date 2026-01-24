class ActivityEvent(BaseModel):
    schema_version: Literal["1.0"]
    event_id: UUID
    user_id: constr(min_length=1)
    event_type: str
    timestamp: datetime
    source_ip: IPvAnyAddress
    payload: Dict[str, Any]
