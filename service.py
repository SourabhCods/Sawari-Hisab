from llm import client
from schema import RideSummary, RideSummaryResponse


def _to_float(value, default=0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def conclude_summary(ride_details: str, cursor):

    # add each line of text as an individual element of the list

    rides = [line.strip() for line in ride_details.splitlines() if line.strip()]

    for ride in rides:
        print(rides, flush=True)

    ride_summaries = []

    # extract pickup location, drop location, fare, miscellaneous expenses during ride

    response_schema = RideSummary.model_json_schema()

    system_prompt = f"""
        You are an expert analyst in finding key details from a ride described
        in a local language by a driver.

        Extract details only from the ride text provided by the user.
        Do not reuse old data, examples, or previous responses.

        Return only valid JSON that follows this JSON schema:
        {response_schema}
    """
    for ride in rides:
        # calling LLM

        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Ride text: {ride}"},
                ],
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            ride_summary = RideSummary.model_validate_json(content)
        except Exception as e:
            print(f"AI parsing failed for ride '{ride}': {e}", flush=True)
            ride_summary = RideSummary()

        ride_summaries.append(ride_summary)

    for ride_summary in ride_summaries:
        # SAFE AND CORRECT WAY
        query = """
        INSERT INTO rideDetails (pickup_location, drop_location, fare, miscellaneous) 
        VALUES (?, ?, ?, ?)
        """

        # Pass the clean parameters as a tuple
        cursor.execute(
            query,
            (
                ride_summary.pickup_location,
                ride_summary.drop_location,
                _to_float(ride_summary.fare),
                _to_float(ride_summary.miscellaneous),
            ),
        )

    return RideSummaryResponse(rides=ride_summaries).model_dump()
