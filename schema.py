from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class RideDetails(BaseModel):
    data: str = Field(
        description="One or more ride descriptions. Each ride should be on a new line."
    )


class RideSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    pickup_location: str = Field(
        default="",
        description="Pickup/start location for the ride.",
        validation_alias=AliasChoices("pickup_location", "pickup"),
    )
    drop_location: str = Field(
        default="",
        description="Drop/end location for the ride.",
        validation_alias=AliasChoices("drop_location", "drop"),
    )
    fare: float = Field(
        default=0,
        ge=0,
        description="Final fare amount earned from the ride after discount.",
    )
    miscellaneous: float = Field(
        default=0,
        ge=0,
        description="Final extra expense amount paid by the rider for this ride.",
        validation_alias=AliasChoices("miscellaneous", "other"),
    )


class RideSummaryResponse(BaseModel):
    rides: list[RideSummary]
