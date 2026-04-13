import sqlalchemy as sa
import pandas as pd
from urllib.parse import quote_plus
import plotly.express as px
from typing import Any


def wykres_najlepszych(najlepsze_chomiki_df: Any):

  figure = px.bar(
    najlepsze_chomiki_df,
    x = "id_konkurencji", 
    y = "liczba_zwyciestw",
    color = "zwyciezca_konkurencji",
    title = "Najlepsi chomiczy sportowcy w każdej z kategorii",
    labels = {"id_konkurencji" : "Nr konkurencji",
              "liczba_zwyciestw" : "Liczba wszystkich zwycięstw",
              "zwyciezca_konkurencji" : "ID chomika"
              },
    text = "zwyciezca_konkurencji"
  )
  
  figure.update_xaxes(tickmode = "linear", dtick = 1)
  
  # figure.show()
  figure.write_html("najlepsze_chomiki.html")
  

def wykres_kariery(czas_szczytu: Any):

  figure = px.strip(
    czas_szczytu,
    x = "czas_trwania", 
    hover_data = ["id_uczestnika"],
    title = "Czas trwania szczytu kariery chomiczych sportowców",
    labels = {"czas_trwania" : "Czas (w dniach)"} 
  )
  figure.update_traces(marker = dict(size = 10))
  
  prog_percentyl = czas_szczytu["czas_trwania"].quantile(0.8)
  figure.add_vline(
    x = prog_percentyl,
    line_dash = "dash",
    line_color = "red",
    annotation_text = "Próg (Percentyl > 80%)",
    annotation_position = "top"
  )
  mediana = czas_szczytu["czas_trwania"].median()
  figure.add_vline(
    x = mediana,
    line_dash = "dash",
    line_color = "purple",
    annotation_text = "Mediana",
    annotation_position = "top"
  )
  srednia = czas_szczytu["czas_trwania"].mean()
  figure.add_vline(
    x = srednia,
    line_dash = "dash",
    line_color = "green",
    annotation_text = "Średnia",
    annotation_position = "top"
  )
  
  # figure.show()
  figure.write_html("czas_trwania_kariery.html")
  
  
def main():
  
  # połączenie z bazą
  host='giniewicz.it'
  user='team01'
  database='team01'
  port=3306 
  password = quote_plus("te@mzoi")
  engine = sa.create_engine(
      f"mariadb+pymysql://{user}:{password}@{host}:{port}/{database}",
      connect_args={"charset": "utf8mb4"},future=True
  )
  
  con = engine.connect()
  
  # pytanie 1: Znajdź najlepszego chomiczego sportowca w każdej z 
  # kategorii, ile czasu trwa „szczyt kariery” u chomików?
  
  # pobranie danych z potrzebnych tabel
  sportowcy_df = pd.read_sql("SELECT * FROM sportowcy", con)
  zawody_df = pd.read_sql("SELECT * FROM zawody", con)
  konkurencje_zawody_df = pd.read_sql("SELECT * FROM konkurencje_zawody", con)
  konkurencje_uczestnicy_df = pd.read_sql("SELECT * FROM konkurencje_uczestnicy", con)
  zawody_uczestnicy_df = pd.read_sql("SELECT * FROM zawody_uczestnicy", con)
  
  
  # I część pytania: najlepszy chomiczy sportowiec
  
  # najlepszy chomiczy sportowiec, to znaczy taki, który miał jak najwięcej zwycięstw,
  # a w razie remisu, ma ex aequo to samo miejsce
  
  # wyłonienie zwycięskiego chomika z każdej kategorii
  liczba_zwyciestw_df = (konkurencje_zawody_df.groupby([
    "id_konkurencji", "zwyciezca_konkurencji"]).size()
    .reset_index(name = "liczba_zwyciestw"))
  
  ranking_df = liczba_zwyciestw_df.assign(
    ranking = lambda zawodnik: zawodnik.groupby("id_konkurencji")["liczba_zwyciestw"].rank(
      method = 'dense', ascending = False))
  
  najlepsze_chomiki_df = ranking_df[ranking_df["ranking"] == 1]
  
  # narysowanie wykresu z najlepszymi chomikami 
  # (tyle samo zwycięstw w danej kategorii to remis)
  wykres_najlepszych(najlepsze_chomiki_df)
  
  # II część pytania: ile czasu trwa szczyt kariery u chomików
  
  # szczyt kariery uznaję (na potrzeby analizy) jako okres 365 dni od zawodów, w którym dany chomik był
  # lepszy niż 80% pozostałych chomików (miał więcej zwycięstw niż 80% pozostałych chomików)
  
  # chcemy miec tabele, ktora mowi, w ktorych zawodach startowal ktory chomik
  # (i ktory wygral) (czyli w 1 tabeli chcemy id_konkurencji, id_zawodow, id_uczestnika)
  wyniki_df = konkurencje_uczestnicy_df.merge(
    konkurencje_zawody_df,
    on = "id_konkurencji"
  ).merge(
    zawody_uczestnicy_df,
    on = ["id_uczestnika", "id_zawodow"],
    how = "inner"
  )
  
  wyniki_df["zwyciezca"] = (wyniki_df["id_uczestnika"] == wyniki_df["zwyciezca_konkurencji"]).astype(bool)
  
  # łączymy ramke z ramką zawodów, żeby mieć daty zawodów i chomiki, które w nich wygrały
  wyniki_df = wyniki_df.merge(
    zawody_df,
    on = "id_zawodow",
    how = "left"
  )
  
  # wybieramy z tej tabeli tylko te dane, potrzebne do analizy
  wyniki_daty_df = wyniki_df[["id_uczestnika", 
                              "id_zawodow", 
                              "data_zawodow", 
                              "zwyciezca"]]
  
  wyniki_daty_df = wyniki_daty_df.copy()
  wyniki_daty_df["data_zawodow"] = pd.to_datetime(wyniki_daty_df["data_zawodow"])
  wyniki_daty_df = wyniki_daty_df.sort_values(["id_uczestnika","data_zawodow"])
  wyniki_daty_df = wyniki_daty_df.set_index("data_zawodow")
  
  # wyliczamy ile razy w ciągu roku od danych zawodów chomik wygrywał w kolejnych zawodach 
  # długość czytu jego kariery będzie rosła tak długo, jak w kolejnych okresach 365 dni będzie powyżej 80% pozostałych chomików
  wyniki_daty_df["zwyciestwa_w_roku"] = (
    wyniki_daty_df.groupby("id_uczestnika")["zwyciezca"]
    .rolling("365D").sum().reset_index(level = 0, drop = True)
  )
  
  wyniki_daty_df = wyniki_daty_df.reset_index()
  
  # liczymy próg, powyżej którego chomik jest "na szczycie kariery"
  prog_percentyl = wyniki_daty_df["zwyciestwa_w_roku"].quantile(0.8)
  
  szczyt_kariery_df = wyniki_daty_df[
  wyniki_daty_df["zwyciestwa_w_roku"] >= prog_percentyl]  

  czas_szczytu = szczyt_kariery_df.groupby("id_uczestnika")["data_zawodow"].agg(["min","max"]).reset_index()
  
  # liczymy ile trwał szczyt kariery chomika (tzn. jeśli był powyżej 80% chomików w danych to jest "na szczycie")
  czas_szczytu["czas_trwania"] = (czas_szczytu["max"] - czas_szczytu["min"]).dt.days + 1
  
  wykres_kariery(czas_szczytu)
  
  con.close()
  
if __name__ == "__main__":
  main()