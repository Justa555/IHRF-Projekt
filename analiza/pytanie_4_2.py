import mysql.connector
import pandas as pd
import plotly.express as px
from typing import Any


def wykres_panstw_widzow(widzowie_panstwa_df: Any):
  
  figure = px.bar(
    widzowie_panstwa_df,
    x = "panstwo",
    y = "suma_widzow",
    color = "panstwo",
    title = "Liczba widzów w zależności od państwa",
    labels = {"panstwa" : "Państwa", "suma_widzow" : "Liczba widzów"}
  )
  figure.show()

def wykres_miast_widzow(widzowie_panstwa_df: Any):
  
  figure = px.bar(
    widzowie_panstwa_df,
    x = "miasto",
    y = "suma_widzow",
    color = "panstwo",
    title = "Liczba widzów w zależności od miasta",
    labels = {"miasta": "Miasta", "panstwa" : "Państwa", "suma_widzow" : "Liczba widzów"}
  )
  figure.show()

def main():
  
  con = mysql.connector.connect(
  host = 'giniewicz.it',
  user = 'team01',
  password = 'te@mzoi',
  database = 'team01'
  )
  
  cursor = con.cursor()
  
  # pytanie 4.2: W których państwach chomicze zawody są najpopularniejsze (największa liczba widzów)? W których miastach (wśród tych państw)?
  
  zapytanie = """
  SELECT panstwa.panstwo, 
  SUM(zawody.liczba_widzow) as suma_widzow
  FROM zawody JOIN miasta 
  ON miasta.id_miasta = zawody.id_miasta
  JOIN panstwa ON miasta.id_panstwa = panstwa.id_panstwa
  GROUP BY panstwa.panstwo
  """
  
  cursor.execute(zapytanie)
  
  widzowie_panstwa_df = pd.DataFrame(cursor.fetchall())
  widzowie_panstwa_df.columns = [kolumna[0] for kolumna in cursor.description]
  
  wykres_panstw_widzow(widzowie_panstwa_df)
  
  zapytanie_2 = """
  SELECT panstwa.panstwo, 
  miasta.miasto, 
  SUM(zawody.liczba_widzow) as suma_widzow
  FROM zawody JOIN miasta 
  ON miasta.id_miasta = zawody.id_miasta
  JOIN panstwa ON miasta.id_panstwa = panstwa.id_panstwa
  GROUP BY miasta.miasto
  """
  
  cursor.execute(zapytanie_2)
  
  widzowie_miasta_df = pd.DataFrame(cursor.fetchall())
  widzowie_miasta_df.columns = [kolumna[0] for kolumna in cursor.description]
  
  wykres_miast_widzow(widzowie_miasta_df)
  
  con.close()
  
if __name__ == "__main__":
  main()