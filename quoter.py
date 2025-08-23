from pydantic import BaseModel
from swdata import vehicles, starships, cache_data_if_needed


class QuoteRequest(BaseModel):
    """
    Represents a request for a quote, including details about vehicles and distance.

    This class is used to model the data required when requesting a quote for a service
    involving a list of vehicles and a specific distance to be considered. It inherits
    from BaseModel for further extensions or integrations.

    :ivar vehicles_list: The list of vehicles involved in the request.
    :type vehicles_list: list[str]
    :ivar distance: The distance (in units) relevant to the request.
    :type distance: int
    """
    vehicles_list: list[str]
    distance: int


class QuoteResponse:
    """
    Represents the response containing starship quotes, including the cheapest starship,
    the fastest starship, and any upsell recommendations.

    This class is designed to encapsulate the details of starship quotes for
    various scenarios, allowing easy access to specific options like the cheapest
    or fastest starship, as well as any upselling suggestions tailored to the user.

    :ivar cheapest_starship: The starship option with the lowest cost.
    :ivar fastest_starship: The starship option with the fastest speed.
    :ivar upsell: Additional upsell recommendations associated with the quotes.
    """
    def __init__(self, cheapest_starship, fastest_starship, upsell):
        """
        Represents a class to initialize and hold information about starships and
        upsell offers. The attributes store details about the cheapest and fastest
        starships, along with any additional upsell information.

        :param cheapest_starship: The cheapest starship available.
        :type cheapest_starship: str

        :param fastest_starship: The fastest starship available.
        :type fastest_starship: str

        :param upsell: The potential upsell offer, if any.
        :type upsell: str
        """
        self.cheapest_starship = cheapest_starship
        self.fastest_starship = fastest_starship
        self.upsell = upsell


def calculate_quote(vehicle_names, distance):
    """
    Calculates a shipping quote for transporting cargo based on the provided vehicle names
    and distance. This function determines the total cargo weight from the specified
    vehicles and identifies suitable starships that can accommodate the weight and
    travel the specified distance. The function then selects the cheapest and fastest
    starships from the list of suitable starships. Additionally, it recommends an upsell
    if a viable alternative starship exists under specific criteria.

    Raised exceptions ensure that information about unsupported vehicles or unavailability
    of suitable starships is communicated.

    :param vehicle_names: A list of names of vehicles whose total cargo is to be transported.
    :type vehicle_names: list of str
    :param distance: The distance the cargo needs to be transported.
    :type distance: int
    :return: A `QuoteResponse` object containing details about the cheapest starship,
             fastest starship, and an upsell option, if available.
    :rtype: QuoteResponse
    :raises Exception: If a vehicle in `vehicle_names` is not found.
    :raises Exception: If no suitable starships are available for the provided cargo weight
                       and distance.
    """
    vehicles_total_weight = 0
    for vehicle_name in vehicle_names:
        if vehicle_name not in vehicles:
            raise Exception(f"Vehicle {vehicle_name} not found")
        vehicles_total_weight += vehicles[vehicle_name].cargo_capacity

    possible_starships = [starship for starship in starships.values()
                          if starship.can_fit_cargo(vehicles_total_weight) and starship.can_reach_distance(distance)]

    if not possible_starships:
        raise Exception("No possible starships found")

    possible_starships.sort(key=lambda starship: starship.mega_lights, reverse=True)
    fastest_starship = possible_starships[0]

    possible_starships.sort(key=lambda starship: starship.operation_cost(distance))
    cheapest_starship = possible_starships[0]

    upsell = None
    if len(possible_starships) > 1 and possible_starships[1].name != "Millennium Falcon":
        upsell = possible_starships[1]
    elif len(possible_starships) > 2:
        upsell = possible_starships[2]

    return QuoteResponse(
        cheapest_starship=cheapest_starship.name,
        fastest_starship=fastest_starship.name,
        upsell=upsell.name if upsell else None
    )


def process_quote(quote_request: QuoteRequest):
    """
    Processes the given quote request by calculating the quote based on the provided vehicle
    list and distances. Calls an intermediate function to handle caching data if necessary
    before calculating the quote.

    :param quote_request: The quote request containing the vehicle list and distance
        for which the quote will be calculated
    :type quote_request: QuoteRequest
    :return: The calculated quote based on the provided vehicle list and distance
    """
    cache_data_if_needed()
    return calculate_quote(quote_request.vehicles_list, quote_request.distance)
