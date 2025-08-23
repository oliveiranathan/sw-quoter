import json
import re
import requests
import os

BASE_URL = os.environ.get("BASE_API_URL", "https://swapi.bry.com.br/api")


class Starship:
    """
    Represents a starship with its specifications and operations.

    This class defines a starship with attributes such as name, minimum crew size,
    cargo capacity, speed measured in MGLT (Megalight per hour), and the duration for
    which it can remain operational as a consumables supply. It provides methods
    for instantiation from a JSON string, determining if the starship can fit a
    given cargo or reach a specified distance, and calculating the operational cost
    for a journey.

    :ivar name: The name of the starship.
    :type name: str
    :ivar crew: The minimum number of crew members required to operate the starship.
    :type crew: int
    :ivar cargo_capacity: The maximum cargo capacity of the starship in units.
    :type cargo_capacity: int
    :ivar mega_lights: The speed of the starship in MGLT (Megalight per hour).
    :type mega_lights: int
    :ivar consumables: The operational duration supported by the starship's
        supply of consumables (e.g., food, water, fuel), expressed in time
        units such as years, months, weeks, etc.
    :type consumables: str
    """

    def __init__(self, name, crew, cargo_capacity, mglt, consumables):
        """
        Initializes a spacecraft object with attributes for name, crew size, cargo capacity,
        speed in mega lights, and consumables duration.

        :param name: The name of the spacecraft
        :type name: str
        :param crew: The minimum number of personnel required to operate the spacecraft
        :type crew: int
        :param cargo_capacity: The maximum cargo capacity of the spacecraft in metric tons
        :type cargo_capacity: int
        :param mglt: The maximum speed of the spacecraft in mega lights per hour
        :type mglt: int
        :param consumables: The time period the spacecraft can sustain its crew without resupply
        :type consumables: str
        """
        self.name = name
        self.crew = crew
        self.cargo_capacity = cargo_capacity
        self.mega_lights = mglt
        self.consumables = consumables

    @classmethod
    def from_json(cls, json_string):
        """
        Create an instance of the class from a JSON string.

        This method parses a JSON string to extract relevant information required
        to instantiate the class. If any mandatory data fields have a value of
        "unknown", the method will return None.

        :param json_string: A JSON formatted string containing the data required
            to create an instance of the class.
        :type json_string: str
        :return: An instance of the class if all required fields contain valid
            data, otherwise None.
        :rtype: cls | None
        """
        data = json.loads(json_string)
        if "unknown" in data["crew"] or "unknown" in data["cargo_capacity"] or "unknown" in data["MGLT"]:
            return None
        return cls(
            name=data["name"],
            crew=int(re.split(r'[-,]', data["crew"])[0]),
            cargo_capacity=int(data["cargo_capacity"]),
            mglt=int(data["MGLT"]),
            consumables=data["consumables"]
        )

    def __repr__(self):
        """
        Provide a string representation of the Starship with key attributes for
        quick identification.

        :return: A string containing the name, cargo capacity, mega lights,
                 consumables, and crew details of the Starship.
        :rtype: str
        """
        return (f"<Starship {self.name}, {self.cargo_capacity} capacity, {self.mega_lights} MGLT, {self.consumables},"
                f" {self.crew} crew>")

    def can_fit_cargo(self, cargo_weight):
        """
        Determines if the cargo weight can fit within the cargo capacity.

        This method checks if the given cargo weight is less than or
        equal to the available cargo capacity of the instance.

        :param cargo_weight: The weight of the cargo to be loaded.
        :type cargo_weight: int
        :return: True if the cargo can fit within the capacity, False otherwise.
        :rtype: bool
        """
        return self.cargo_capacity >= cargo_weight

    def can_reach_distance(self, distance):
        """
        Determines if the distance can be reached based on the object's speed and
        available consumables.

        This function calculates whether a specified distance can be traveled
        using the object's given `mega_lights` speed and available consumables,
        considering the unit of time specified in the `consumables` attribute.

        :param distance: The distance to be traveled in mega lights.
        :type distance: int
        :return: True if the distance can be reached with the available
            consumables, otherwise False.
        :rtype: bool
        """
        time_to_reach_in_hours = distance / self.mega_lights
        consumables_for = int(self.consumables.split(" ")[0])
        if "year" in self.consumables:  # ignoring leap years
            return time_to_reach_in_hours / 24 / 365 <= consumables_for
        elif "month" in self.consumables:  # considering months as 30 days
            return time_to_reach_in_hours / 24 / 30 <= consumables_for
        elif "week" in self.consumables:
            return time_to_reach_in_hours / 24 / 7 <= consumables_for
        elif "day" in self.consumables:
            return time_to_reach_in_hours / 24 <= consumables_for
        else:  # hours
            return time_to_reach_in_hours <= consumables_for

    def operation_cost(self, distance):
        """
        Calculates the operational cost based on the distance.

        The method determines the time required to reach a destination based
        on the distance provided and the speed of the ship (measured in
        mega lights per hour). The operational cost is then calculated using
        this time, the number of crew members, and a fixed cost multiplier.

        :param distance: The distance to the destination in mega lights.
        :type distance: int
        :return: The total operational cost in monetary units.
        :rtype: int
        """
        time_to_reach_in_days = distance / self.mega_lights / 24
        return time_to_reach_in_days * self.crew * 100


class Vehicle:
    """
    Represents a vehicle with a name and cargo capacity.

    This class allows creating vehicle instances, parsing vehicle data from
    a JSON string, and provides a string representation. It is particularly
    used to store data pulled from the Star Wars API.

    :ivar name: The name of the vehicle.
    :type name: str
    :ivar cargo_capacity: The cargo capacity of the vehicle.
    :type cargo_capacity: int
    """

    def __init__(self, name, cargo_capacity):
        """
        Represents a vehicle with a name and cargo capacity.

        A Vehicle object is used to store information about its name and the
        capacity it can carry as cargo.

        :param name: The name of the vehicle.
        :type name: str
        :param cargo_capacity: The maximum cargo capacity of the vehicle.
        :type cargo_capacity: int
        """
        self.name = name
        self.cargo_capacity = cargo_capacity

    @classmethod
    def from_json(cls, json_string):
        """
        Create an instance of the class from a JSON string.

        This method parses a JSON string to extract relevant information about an object. If the
        `cargo_capacity` in the JSON data is marked as "unknown" or "none", the method will return
        `None`. Otherwise, it will create and return an instance of the class using the provided
        data.

        :param json_string: JSON-formatted string containing the data to create an object instance.
        :type json_string: str

        :return: A new instance of the class if the data is valid, or `None` if `cargo_capacity`
                 is "unknown" or "none".
        :rtype: cls or None
        """
        data = json.loads(json_string)
        if "unknown" in data["cargo_capacity"] or "none" in data["cargo_capacity"]:
            return None
        return cls(
            name=data["name"],
            cargo_capacity=int(data["cargo_capacity"])
        )

    def __repr__(self):
        """
        Provides a string representation of the Vehicle object for debugging and logging
        purposes. This is intended to return a concise and human-readable description of
        the Vehicle instance, including its name and cargo capacity attributes.

        :return: A formatted string representation of the Vehicle instance.
        :rtype: str
        """
        return f"<Vehicle {self.name}, {self.cargo_capacity} capacity>"


# caches to reduce API calls
starships = {}
vehicles = {}


def populate_starships():
    """
    Fetches and populates a global dictionary of starships from an API endpoint.

    The function retrieves data from an API endpoint for starships and processes each
    starship object, storing it in a global dictionary keyed by their names. If any
    starship cannot be processed, a count of unprocessed objects is maintained. The function
    handles paginated responses and ensures all data is fetched. An exception is raised
    if the total processed and skipped starships do not match the expected count
    reported by the API.

    :raises Exception: If the API response status is not 200.
    :raises Exception: If the total processed starships and skipped items combined
                       do not match the count reported by the API.

    :return: None
    """
    response = requests.get(f"{BASE_URL}/starships/")
    has_next = True
    count = 0
    none_count = 0
    while has_next:
        if response.status_code != 200:
            raise Exception("Error getting starships")
        count = response.json()["count"]
        for starship in response.json()["results"]:
            starship_obj = Starship.from_json(json.dumps(starship))
            if starship_obj:
                starships[starship_obj.name] = starship_obj
            else:
                none_count += 1
        has_next = response.json()["next"] is not None
        if has_next:
            response = requests.get(response.json()["next"])
    if len(starships) + none_count < count:
        raise Exception("Error getting starships")
    print(f"Starships populated ({count}). Skipped {none_count} because of unknown data.")


def populate_vehicles():
    """
    Fetches vehicle data from a specified API endpoint and processes it into Vehicle objects.
    Utilizes pagination to handle all available vehicle data. If any data cannot be processed
    into valid Vehicle objects, this is tracked and skipped. Verifies that all expected data
    has been processed successfully. An exception is raised in case of API fetch failure
    or mismatch in data count.

    :raises Exception: If there is an error retrieving vehicles or a mismatch in the total count of vehicles.
    :raises Exception: If the API response status is not 200.

    :return: None
    """
    response = requests.get(f"{BASE_URL}/vehicles/")
    has_next = True
    count = 0
    none_count = 0
    while has_next:
        if response.status_code != 200:
            raise Exception("Error getting vehicles")
        count = response.json()["count"]
        for vehicle in response.json()["results"]:
            vehicle_obj = Vehicle.from_json(json.dumps(vehicle))
            if vehicle_obj:
                vehicles[vehicle_obj.name] = vehicle_obj
            else:
                none_count += 1
        has_next = response.json()["next"] is not None
        if has_next:
            response = requests.get(response.json()["next"])
    if len(vehicles) + none_count < count:
        raise Exception("Error getting vehicles")
    print(f"Vehicles populated ({count}). Skipped {none_count} because of unknown data.")


def cache_data_if_needed():
    """
    Checks if data for starships and vehicles needs to be cached, and populates
    them if they are not yet available.

    :raises Exception: If data cannot be populated for some reason

    :return: None
    """
    if not starships:
        populate_starships()
    if not vehicles:
        populate_vehicles()
