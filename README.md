# Hyresvärdar i FAF 2027

**Bolag med mer långfristig skuld per omsättningskrona har i regel något högre EBITDA-marginal och något lägre avkastning på eget kapital.** Bland de 464 bolag där båda måtten går att jämföra med långfristig skuld delad med omsättning är rangkorrelationerna 0,143 respektive −0,161. Sambanden är svaga. När EBITDA mäts mot bokförda tillgångar i stället för omsättning blir sambandet negativt (ρ = −0,380 för 473 bolag). Det finns inget entydigt stöd för att mer belånade bolag är mer lönsamma.

[Hämta den interaktiva rapporten](https://github.com/gustavnystrom777/hyresvardar-faf-2027/raw/refs/heads/main/rapport.html) och öppna filen i en webbläsare. Välj mått, period, bransch eller postort. Klicka på en punkt eller ett namn för tre bokslut, snitt och källor. Rapporten fungerar offline.

- [Bolagsregister](data/register.csv) med 716 bolag och kandidater, inklusive bortfall
- [Bokslut och nyckeltal](data/bokslut.csv) med 1 670 rader för 558 bolag över 1,5 mkr
- [Metod, täckning och känslighetsanalys](METOD.md) samt [samtliga beräkningar per år](data/sammanfattning.json)

## Belåning och marginal

För 473 bolag finns både långfristig skuld och EBITDA-marginal i senaste bokslutet. Spearmans ρ är 0,147 och Pearsons r är 0,033. Medianmarginalen är 52,6 % för bolag utan långfristig skuld och 58,8 % för bolag vars långfristiga skuld överstiger nio årsomsättningar. Mellangrupperna följer inget jämnt stigande mönster.

![Spridningsdiagram med EBITDA-marginal och skuld i förhållande till omsättning](spridning.png)

## Belåning och avkastning på eget kapital

För de 544 bolag där ROE kan jämföras med belåning är ρ −0,154. Stora förluster i bolag med mycket litet eget kapital drar ned medelvärdet. Jämför i första hand medianerna.

![Spridningsdiagram med avkastning på eget kapital och belåning](avkastning.png)

Diagrammen visar ett förstorat utsnitt. Samtliga giltiga par ingår i statistiken. I rapporten visar knappen **Visa alla punkter** även yttervärdena.

## Senaste tillgängliga bokslut per bolag

Varje bolag väger lika. Antalet varierar med datatillgången och med vilka nämnare som är positiva.

| Mått | Antal | Medelvärde | Median |
|---|---:|---:|---:|
| Omsättning | 558 | 95,83 mkr | 5,81 mkr |
| EBITDA | 474 | 42,10 mkr | 2,75 mkr |
| Årets resultat | 558 | 12,92 mkr | 0,26 mkr |
| Tillgångar | 558 | 608,66 mkr | 77,15 mkr |
| Eget kapital | 557 | 81,79 mkr | 10,08 mkr |
| Långfristiga skulder | 554 | 290,41 mkr | 30,87 mkr |
| Räntekostnad | 500 | 12,37 mkr | 1,48 mkr |
| EBITDA-marginal | 474 | 60,24 % | 52,59 % |
| Lång skuld / omsättning | 554 | 7,32× | 5,89× |
| Omsättning / lång skuld | 469 | 586,40 % | 13,63 % |
| Skulder / eget kapital | 551 | 137,01× | 5,25× |
| Lång skuld / tillgångar | 554 | 48,02 % | 52,83 % |
| Räntekostnad / lång skuld | 424 | 39,51 % | 3,66 % |
| Räntekostnad / alla skulder | 500 | 3,26 % | 3,09 % |
| Avkastning på eget kapital | 547 | −129,32 % | 2,58 % |

[Vapenskiölden Förvaltning](https://www.starkabolag.se/foretag/vapenskiolden-forvaltning-aktiebolag-556465-4134) redovisar 250,8 mkr i övriga rörelseposter netto mot 3,4 mkr i nettoomsättning. Utan den observationen sjunker genomsnittsmarginalen från 60,2 % till 44,9 %. Mycket små långfristiga skulder kan på samma sätt ge extrema kvoter för omsättning och ränta. Ränta delad med långfristig skuld är ingen uppskattning av avtalad låneränta.

## Kör lokalt

`python3 analys.py` bygger om `rapport.html` och `data/sammanfattning.json` från de sparade uppgifterna med Python 3.10 eller senare. `python3 -m unittest` kontrollerar bland annat formler, urval, balansräkningar och att CSV-filerna stämmer. Ingen nätverksanslutning behövs.

Underlaget utgår från [Hyresgästföreningens lista](https://www.hyresgastforeningen.se/globalassets/hyresvardar-faf-2027.pdf). Uttag den 30 december 2026. FAF 2027 är listans beteckning. Boksluten avser tidigare perioder.
