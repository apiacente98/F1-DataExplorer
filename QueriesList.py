from pymongo import MongoClient
from matplotlib import pyplot as plt

# Connessione al database
client = MongoClient(
    "mongodb://localhost:27017/",
    serverSelectionTimeoutMS=5000
)
db = client["F1DataExplorer"]


# Query 1 - Informazioni di un pilota
def query1(forename, surname):
    return list(db.Drivers.find(
        {"forename": forename, "surname": surname},
        {"_id": 0}
    ))


# Query 2 - Informazioni di una scuderia
def query2(name):
    return list(db.Constructors.find(
        {"name": name},
        {"_id": 0}
    ))


# Query 3 - Informazioni di un circuito
def query3(name):
    return list(db.Circuits.find(
        {"name": name},
        {"_id": 0}
    ))

# Query 4 - Gran Premi di una stagione
def query4(year):
    pipeline = [
        {
            "$match": {"year": year}
        },
        {
            "$lookup": {
                "from": "Circuits",
                "localField": "circuitId",
                "foreignField": "circuitId",
                "as": "circuit"
            }
        },
        {
            "$unwind": "$circuit"
        },
        {
            "$sort": {"round": 1}
        },
        {
            "$project": {
                "_id": 0,
                "raceId": 1,
                "year": 1,
                "round": 1,
                "name": 1,
                "date": 1,
                "circuitName": "$circuit.name",
                "location": "$circuit.location",
                "country": "$circuit.country"
            }
        }
    ]

    return list(db.Races.aggregate(pipeline))

# Query 5 - Risultati di una gara
def query5(year, name):
    pipeline = [
        {
            "$match": {
                "year": year,
                "name": name
            }
        },
        {
            "$lookup": {
                "from": "Results",
                "localField": "raceId",
                "foreignField": "raceId",
                "as": "result"
            }
        },
        {
            "$unwind": "$result"
        },
        {
            "$lookup": {
                "from": "Drivers",
                "localField": "result.driverId",
                "foreignField": "driverId",
                "as": "driver"
            }
        },
        {
            "$unwind": "$driver"
        },
        {
            "$lookup": {
                "from": "Constructors",
                "localField": "result.constructorId",
                "foreignField": "constructorId",
                "as": "constructor"
            }
        },
        {
            "$unwind": "$constructor"
        },
        {
            "$sort": {"result.positionOrder": 1}
        },
        {
            "$project": {
                "_id": 0,
                "raceId": 1,
                "year": 1,
                "name": 1,
                "forename": "$driver.forename",
                "surname": "$driver.surname",
                "constructor": "$constructor.name",
                "grid": "$result.grid",
                "position": "$result.positionText",
                "points": "$result.points",
                "laps": "$result.laps"
            }
        }
    ]

    return list(db.Races.aggregate(pipeline))


if __name__ == "__main__":
    print("QUERY 1:")
    print(query1("Lewis", "Hamilton"))

    print("\nQUERY 2:")
    print(query2("Ferrari"))

    print("\nQUERY 3:")
    print(query3("Autodromo Nazionale di Monza"))

    print("\nQUERY 4:")
    risultati = query4(2023)

    for risultato in risultati:
        print(risultato)

    print("\nTotale Gran Premi:", len(risultati))

    print("\nQUERY 5:")
    risultati = query5(2023, "Italian Grand Prix")

    for risultato in risultati:
        print(risultato)

    print("\nTotale risultati:", len(risultati))


