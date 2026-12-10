import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from pymongo import MongoClient


# Percorso dei file CSV originali
DATASET_PATH = Path(__file__).resolve().parent / "dataset"


# Lettura dei file CSV originali
def leggi_dataset():

    datasets = {
        "Drivers": pd.read_csv(
            DATASET_PATH / "drivers.csv",
            na_values=[r"\N"],
            keep_default_na=False
        ),

        "Constructors": pd.read_csv(
            DATASET_PATH / "constructors.csv",
            na_values=[r"\N"],
            keep_default_na=False
        ),

        "Circuits": pd.read_csv(
            DATASET_PATH / "circuits.csv",
            na_values=[r"\N"],
            keep_default_na=False
        ),

        "Races": pd.read_csv(
            DATASET_PATH / "races.csv",
            na_values=[r"\N"],
            keep_default_na=False
        ),

        "Results": pd.read_csv(
            DATASET_PATH / "results.csv",
            na_values=[r"\N"],
            keep_default_na=False
        ),

        "DriverStandings": pd.read_csv(
            DATASET_PATH / "driver_standings.csv",
            na_values=[r"\N"],
            keep_default_na=False
        )
    }

    return datasets


# Preparazione dei dataset
def preparaDataset(datasets):

    # Eliminazione degli attributi superflui dei piloti
    datasets["Drivers"] = datasets["Drivers"].drop(
        columns=["driverRef", "url"]
    )

    # Eliminazione degli attributi superflui delle scuderie
    datasets["Constructors"] = datasets["Constructors"].drop(
        columns=["constructorRef", "url"]
    )

    # Eliminazione degli attributi superflui dei circuiti
    datasets["Circuits"] = datasets["Circuits"].drop(
        columns=["circuitRef", "alt", "url"]
    )

    # Eliminazione delle informazioni temporali non utilizzate
    datasets["Races"] = datasets["Races"].drop(
        columns=[
            "time", "url",
            "fp1_date", "fp1_time",
            "fp2_date", "fp2_time",
            "fp3_date", "fp3_time",
            "quali_date", "quali_time",
            "sprint_date", "sprint_time"
        ]
    )

    # Eliminazione delle informazioni cronometriche
    datasets["Results"] = datasets["Results"].drop(
        columns=[
            "time", "milliseconds",
            "fastestLap", "rank",
            "fastestLapTime", "fastestLapSpeed"
        ]
    )

    return datasets

# Verifica degli identificativi e dei riferimenti
def verificaDataset(datasets):

    identificativi = {
        "Drivers": "driverId",
        "Constructors": "constructorId",
        "Circuits": "circuitId",
        "Races": "raceId",
        "Results": "resultId",
        "DriverStandings": "driverStandingsId"
    }
    # Verifica degli identificativi univoci
    for nome, attributo in identificativi.items():

        if (
            datasets[nome][attributo].isna().any()
            or datasets[nome][attributo].duplicated().any()
        ):
            raise ValueError(
                f"Identificativi non validi in {nome}"
            )
    # Relazioni tra le collection
    relazioni = [
        ("Races", "circuitId", "Circuits"),
        ("Results", "raceId", "Races"),
        ("Results", "driverId", "Drivers"),
        ("Results", "constructorId", "Constructors"),
        ("DriverStandings", "raceId", "Races"),
        ("DriverStandings", "driverId", "Drivers")
    ]
    # Verifica dei riferimenti
    for origine, attributo, destinazione in relazioni:

        if not datasets[origine][attributo].isin(
            datasets[destinazione][attributo]
        ).all():
            raise ValueError(
                f"Riferimenti non validi: "
                f"{origine} - {destinazione}"
            )
    print("\nIdentificativi univoci: verifica superata.")
    print("Integrita dei riferimenti: verifica superata.")

# Popolamento del database
def popolaDB(datasets):

    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    db = client["F1DataExplorer"]

    try:
        # Controllo per evitare inserimenti duplicati
        for nome in datasets:
            if db[nome].count_documents({}) > 0:
                raise ValueError(
                    f"La collection {nome} contiene gia documenti."
                )

        for nome, df in datasets.items():

            # Conversione dei dati in JSON
            documenti = json.loads(
                df.to_json(orient="records")
            )

            for documento in documenti:

                # Conversione degli attributi interi
                if nome in ["Drivers", "Results"]:
                    if documento["number"] is not None:
                        documento["number"] = int(
                            documento["number"]
                        )

                if nome == "Results":
                    if documento["position"] is not None:
                        documento["position"] = int(
                            documento["position"]
                        )

                # Conversione delle date
                if nome == "Drivers":
                    documento["dob"] = datetime.strptime(
                        documento["dob"], "%Y-%m-%d"
                    )

                if nome == "Races":
                    documento["date"] = datetime.strptime(
                        documento["date"], "%Y-%m-%d"
                    )

            # Inserimento nella collection
            risultato = db[nome].insert_many(documenti)

            print(
                f"Collection {nome}: "
                f"{len(risultato.inserted_ids)} documenti inseriti."
            )

    finally:
        client.close()

# Creazione degli indici
def creaIndici():

    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    db = client["F1DataExplorer"]

    try:
        # Drivers
        db.Drivers.create_index("driverId", unique=True)
        db.Drivers.create_index(
            [("forename", 1), ("surname", 1)]
        )

        # Constructors
        db.Constructors.create_index(
            "constructorId", unique=True
        )
        db.Constructors.create_index("name")

        # Circuits
        db.Circuits.create_index("circuitId", unique=True)
        db.Circuits.create_index("name")

        # Races
        db.Races.create_index("raceId", unique=True)
        db.Races.create_index("year")
        db.Races.create_index("circuitId")

        # Results
        db.Results.create_index("resultId", unique=True)
        db.Results.create_index("raceId")
        db.Results.create_index("driverId")
        db.Results.create_index("constructorId")

        # DriverStandings
        db.DriverStandings.create_index(
            "driverStandingsId", unique=True
        )
        db.DriverStandings.create_index("raceId")
        db.DriverStandings.create_index("driverId")

        print("Indici creati correttamente.")

    finally:
        client.close()


# Inizializzazione del database
if __name__ == "__main__":

    datasets = leggi_dataset()

    datasets = preparaDataset(datasets)

    verificaDataset(datasets)

    popolaDB(datasets)

    creaIndici()
