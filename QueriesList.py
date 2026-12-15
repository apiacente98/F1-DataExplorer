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

# Query 6 - Classifica finale dei piloti di una stagione
def query6(year):
    pipeline = [
        {
            "$match": {"year": year}
        },
        {
            "$sort": {"round": -1}
        },
        {
            "$limit": 1
        },
        {
            "$lookup": {
                "from": "DriverStandings",
                "localField": "raceId",
                "foreignField": "raceId",
                "as": "standing"
            }
        },
        {
            "$unwind": "$standing"
        },
        {
            "$lookup": {
                "from": "Drivers",
                "localField": "standing.driverId",
                "foreignField": "driverId",
                "as": "driver"
            }
        },
        {
            "$unwind": "$driver"
        },
        {
            "$sort": {"standing.position": 1}
        },
        {
            "$project": {
                "_id": 0,
                "year": 1,
                "raceId": 1,
                "forename": "$driver.forename",
                "surname": "$driver.surname",
                "position": "$standing.position",
                "points": "$standing.points",
                "wins": "$standing.wins"
            }
        }
    ]

    return list(db.Races.aggregate(pipeline))


# Query 7 - Scuderie per cui ha gareggiato un pilota
def query7(forename, surname):
    pipeline = [
        {
            "$match": {
                "forename": forename,
                "surname": surname
            }
        },
        {
            "$lookup": {
                "from": "Results",
                "localField": "driverId",
                "foreignField": "driverId",
                "as": "result"
            }
        },
        {
            "$unwind": "$result"
        },
        {
            "$group": {
                "_id": {
                    "driverId": "$driverId",
                    "constructorId": "$result.constructorId"
                },
                "forename": {"$first": "$forename"},
                "surname": {"$first": "$surname"}
            }
        },
        {
            "$lookup": {
                "from": "Constructors",
                "localField": "_id.constructorId",
                "foreignField": "constructorId",
                "as": "constructor"
            }
        },
        {
            "$unwind": "$constructor"
        },
        {
            "$sort": {"constructor.name": 1}
        },
        {
            "$project": {
                "_id": 0,
                "forename": 1,
                "surname": 1,
                "constructorId": "$_id.constructorId",
                "constructor": "$constructor.name"
            }
        }
    ]

    return list(db.Drivers.aggregate(pipeline))


# Query 8 - Vittorie di un pilota per stagione
def query8(forename, surname):
    pipeline = [
        {
            "$match": {
                "forename": forename,
                "surname": surname
            }
        },
        {
            "$lookup": {
                "from": "Results",
                "localField": "driverId",
                "foreignField": "driverId",
                "as": "result"
            }
        },
        {
            "$unwind": "$result"
        },
        {
            "$match": {"result.position": 1}
        },
        {
            "$lookup": {
                "from": "Races",
                "localField": "result.raceId",
                "foreignField": "raceId",
                "as": "race"
            }
        },
        {
            "$unwind": "$race"
        },
        {
            "$group": {
                "_id": {
                    "driverId": "$driverId",
                    "year": "$race.year"
                },
                "forename": {"$first": "$forename"},
                "surname": {"$first": "$surname"},
                "wins": {"$sum": 1} #incrementa di un'unità il conteggio per ogni documento corrispondente a una vittoria all'interno della stessa stagione
            }
        },
        {
            "$sort": {"_id.year": 1}
        },
        {
            "$project": {
                "_id": 0,
                "forename": 1,
                "surname": 1,
                "year": "$_id.year",
                "wins": 1
            }
        }
    ]

    return list(db.Drivers.aggregate(pipeline))

# Rappresentazione grafica della Query 8
def graficoQuery8(risultati):
    if not risultati:
        return

    anni = [str(risultato["year"]) for risultato in risultati]
    vittorie = [risultato["wins"] for risultato in risultati]

    plt.figure(figsize=(10, 5))
    plt.bar(anni, vittorie)
    plt.xlabel("Stagione")
    plt.ylabel("Numero di vittorie")
    plt.title("Vittorie del pilota per stagione")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# Query 9 - Numero complessivo di vittorie di un pilota
def query9(forename, surname):
    pipeline = [
        {"$match": {
            "forename": forename,
            "surname": surname
        }},
        {"$lookup": {
            "from": "Results",
            "localField": "driverId",
            "foreignField": "driverId",
            "as": "result"
        }},
        {"$unwind": "$result"},
        {"$match": {
            "result.position": 1
        }},
        {"$group": {
            "_id": "$driverId",
            "forename": {"$first": "$forename"},
            "surname": {"$first": "$surname"},
            "wins": {"$sum": 1}
        }},
        {"$project": {
            "_id": 0,
            "forename": 1,
            "surname": 1,
            "wins": 1
        }}
    ]

    return list(db.Drivers.aggregate(pipeline))


# Query 10 - Vittorie di un pilota per circuito
def query10(forename, surname):
    pipeline = [
        {"$match": {
            "forename": forename,
            "surname": surname
        }},
        {"$lookup": {
            "from": "Results",
            "localField": "driverId",
            "foreignField": "driverId",
            "as": "result"
        }},
        {"$unwind": "$result"},
        {"$match": {
            "result.position": 1
        }},
        {"$lookup": {
            "from": "Races",
            "localField": "result.raceId",
            "foreignField": "raceId",
            "as": "race"
        }},
        {"$unwind": "$race"},
        {"$lookup": {
            "from": "Circuits",
            "localField": "race.circuitId",
            "foreignField": "circuitId",
            "as": "circuit"
        }},
        {"$unwind": "$circuit"},
        {"$group": {
            "_id": {
                "driverId": "$driverId",
                "circuitId": "$circuit.circuitId"
            },
            "forename": {"$first": "$forename"},
            "surname": {"$first": "$surname"},
            "circuitName": {"$first": "$circuit.name"},
            "wins": {"$sum": 1}
        }},
        {"$sort": {
            "wins": -1,
            "circuitName": 1
        }},
        {"$project": {
            "_id": 0,
            "forename": 1,
            "surname": 1,
            "circuitId": "$_id.circuitId",
            "circuitName": 1,
            "wins": 1
        }}
    ]

    return list(db.Drivers.aggregate(pipeline))

def graficoQuery10(risultati):
    if not risultati:
        return

    circuiti = [
        risultato["circuitName"]
        for risultato in risultati
    ]

    vittorie = [
        risultato["wins"]
        for risultato in risultati
    ]

    plt.figure(figsize=(12, 10))
    plt.barh(circuiti, vittorie)
    plt.gca().invert_yaxis()
    plt.xlabel("Numero di vittorie")
    plt.ylabel("Circuito")
    plt.title("Vittorie del pilota per circuito")
    plt.tight_layout()
    plt.show()


# Query 11 - Primi tre classificati di un Gran Premio
def query11(year, name):
    pipeline = [
        {"$match": {
            "year": year,
            "name": name
        }},
        {"$lookup": {
            "from": "Results",
            "localField": "raceId",
            "foreignField": "raceId",
            "as": "result"
        }},
        {"$unwind": "$result"},
        {"$match": {
            "result.position": {"$in": [1, 2, 3]}
        }},
        {"$lookup": {
            "from": "Drivers",
            "localField": "result.driverId",
            "foreignField": "driverId",
            "as": "driver"
        }},
        {"$unwind": "$driver"},
        {"$lookup": {
            "from": "Constructors",
            "localField": "result.constructorId",
            "foreignField": "constructorId",
            "as": "constructor"
        }},
        {"$unwind": "$constructor"},
        {"$sort": {
            "result.position": 1
        }},
        {"$project": {
            "_id": 0,
            "raceId": 1,
            "year": 1,
            "name": 1,
            "position": "$result.position",
            "forename": "$driver.forename",
            "surname": "$driver.surname",
            "constructor": "$constructor.name",
            "points": "$result.points"
        }}
    ]

    return list(db.Races.aggregate(pipeline))


# Query 12 - Distribuzione percentuale delle
# partecipazioni di un pilota per scuderia
def query12(forename, surname):
    pipeline = [
        {"$match": {
            "forename": forename,
            "surname": surname
        }},
        {"$lookup": {
            "from": "Results",
            "localField": "driverId",
            "foreignField": "driverId",
            "as": "result"
        }},
        {"$unwind": "$result"},
        {"$group": {
            "_id": {
                "driverId": "$driverId",
                "raceId": "$result.raceId",
                "constructorId": "$result.constructorId"
            },
            "forename": {"$first": "$forename"},
            "surname": {"$first": "$surname"}
        }},
        {"$group": {
            "_id": {
                "driverId": "$_id.driverId",
                "constructorId": "$_id.constructorId"
            },
            "forename": {"$first": "$forename"},
            "surname": {"$first": "$surname"},
            "participations": {"$sum": 1}
        }},
        {"$lookup": {
            "from": "Constructors",
            "localField": "_id.constructorId",
            "foreignField": "constructorId",
            "as": "constructor"
        }},
        {"$unwind": "$constructor"},
        {"$sort": {
            "participations": -1,
            "constructor.name": 1
        }},
        {"$project": {
            "_id": 0,
            "driverId": "$_id.driverId",
            "forename": 1,
            "surname": 1,
            "constructorId": "$_id.constructorId",
            "constructor": "$constructor.name",
            "participations": 1
        }}
    ]

    risultati = list(db.Drivers.aggregate(pipeline))

    totali = {}

    for risultato in risultati:
        driverId = risultato["driverId"]
        totali[driverId] = (
            totali.get(driverId, 0)
            + risultato["participations"]
        )

    for risultato in risultati:
        risultato["percentage"] = round(
            risultato["participations"]
            / totali[risultato["driverId"]] * 100, 2
        )

    return risultati

def graficoQuery12(risultati):
    if not risultati:
        return

    scuderie = [
        risultato["constructor"]
        for risultato in risultati
    ]

    partecipazioni = [
        risultato["participations"]
        for risultato in risultati
    ]

    plt.figure(figsize=(8, 6))

    plt.pie(
        partecipazioni,
        labels=scuderie,
        autopct="%1.2f%%",
        startangle=90
    )

    plt.title(
        "Distribuzione percentuale delle "
        "partecipazioni per scuderia"
    )

    plt.axis("equal")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    print("QUERY 1:")
    print(query1("Lewis", "Hamilton"))
# --------------------------------------------
    print("\nQUERY 2:")
    print(query2("Ferrari"))
# --------------------------------------------
    print("\nQUERY 3:")
    print(query3("Autodromo Nazionale di Monza"))
# --------------------------------------------
    print("\nQUERY 4:")
    risultati = query4(2023)

    for risultato in risultati:
        print(risultato)

    print("\nTotale Gran Premi:", len(risultati))
# --------------------------------------------
    print("\nQUERY 5:")
    risultati = query5(2023, "Italian Grand Prix")

    for risultato in risultati:
        print(risultato)

    print("\nTotale risultati:", len(risultati))
# --------------------------------------------
    print("\nQUERY 6:")
    risultati = query6(2023)

    for risultato in risultati:
        print(risultato)

    print("\nTotale piloti:", len(risultati))
#--------------------------------------------
    print("\nQUERY 7:")
    risultati = query7("Lewis", "Hamilton")

    for risultato in risultati:
        print(risultato)

    print("\nTotale scuderie:", len(risultati))
# --------------------------------------------
    print("\nQUERY 8:")
    risultati = query8("Lewis", "Hamilton")

    for risultato in risultati:
        print(risultato)

    print("\nTotale stagioni con vittorie:", len(risultati))

    #graficoQuery8(risultati)
#--------------------------------------------
    print("\nQUERY 9:")
    risultati = query9("Lewis", "Hamilton")

    for risultato in risultati:
        print(risultato)
#--------------------------------------------
    print("\nQUERY 10:")
    risultati = query10("Lewis", "Hamilton")

    for risultato in risultati:
        print(risultato)

    print("\nTotale circuiti:", len(risultati))
    print("Totale vittorie:", sum(
        risultato["wins"] for risultato in risultati
    ))

    #graficoQuery10(risultati)
#--------------------------------------------
    print("\nQUERY 11:")
    risultati = query11(2023, "Italian Grand Prix")

    for risultato in risultati:
        print(risultato)

    print("\nTotale risultati:", len(risultati))
# --------------------------------------------
    print("\nQUERY 12:")
    risultati = query12("Lewis", "Hamilton")

    for risultato in risultati:
        print(risultato)

    print("\nTotale scuderie:", len(risultati))

    print("Totale partecipazioni:",
          sum(r["participations"] for r in risultati))

    print("Totale percentuale:",
          round(sum(r["percentage"] for r in risultati), 2))

    graficoQuery12(risultati)