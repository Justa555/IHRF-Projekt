import mysql.connector
import pandas as pd
import plotly.express as px
from typing import Any


def wykres_widzow_chomikow(chomiki_widzowie_db: Any):

  figure = px.bar(
    chomiki_widzowie_db,
    x = "liczba_chomikow",
    y = "liczba_widzow",
    color = "liczba_chomikow",
    title = "Zależność liczby widzów od liczby chomików w zawodach",
    labels = {"liczba_chomikow" : "Liczba chomików", "liczba_widzow" : "Liczba widzów"} 
  )
  
  figure.update_xaxes(tickmode = "linear", dtick = 1)
  
  figure.show()


def wykres_widzow_chomikow_czasu(chomiki_widzowie_db: Any):

  figure = px.scatter(
    chomiki_widzowie_db,
    x = "liczba_chomikow",
    y = "liczba_widzow",
    color = "data",
    title = "Zależność liczby widzów od liczby chomików w kolejnych latach",
    labels = {"data": "Czas", "liczba_chomikow" : "Liczba chomików", "liczba_widzow" : "Liczba widzów"} 
  )
  figure.update_traces(marker = dict(size = 10))
  
  figure.update_xaxes(tickmode = "linear", dtick = 1)
  
  figure.show()


def main():
  
  con = mysql.connector.connect(
  host = 'giniewicz.it',
  user = 'team01',
  password = 'te@mzoi',
  database = 'team01'
  )
  
  cursor = con.cursor()
  
  # pytanie 4.1 Czy zawody z większą liczbą chomików
  # (uczestników) mają większą liczbę widzów? Jak to wygląda
  # na przestrzeni lat?
  
  zapytanie = """
  SELECT 
      zawody.id_zawodow,
      YEAR(zawody.data_zawodow) AS data,
      COUNT(DISTINCT zawody_uczestnicy.id_uczestnika) AS liczba_chomikow,
      zawody.liczba_widzow
  FROM zawody
  JOIN zawody_uczestnicy
      ON zawody.id_zawodow = zawody_uczestnicy.id_zawodow
  GROUP BY zawody.id_zawodow;  
  """

  cursor.execute(zapytanie)
  chomiki_widzowie_db = pd.DataFrame(cursor.fetchall())


  chomiki_widzowie_db.columns = [kolumna[0] for kolumna in cursor.description]
  
  chomiki_tylko_widzowie_db = chomiki_widzowie_db.groupby("liczba_chomikow", as_index=False)["liczba_widzow"].mean()
  
  wykres_widzow_chomikow(chomiki_tylko_widzowie_db)
  
  chomiki_widzowie_lata_db = chomiki_widzowie_db.groupby(["liczba_chomikow", "data"], as_index=False)["liczba_widzow"].mean()
  
  wykres_widzow_chomikow_czasu(chomiki_widzowie_lata_db)

  con.close()
  
if __name__ == "__main__":
  main()