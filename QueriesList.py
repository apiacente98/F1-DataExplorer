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
if __name__ == "__main__":
    print("QUERY 1:")
    print(query1("Lewis", "Hamilton"))

    print("\nQUERY 2:")
    print(query2("Ferrari"))

    print("\nQUERY 3:")
    print(query3("Autodromo Nazionale di Monza"))