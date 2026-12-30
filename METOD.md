# Urval och metod

## Från lista till bokslut

Samtliga 1 377 namn i [Hyresgästföreningens PDF](https://www.hyresgastforeningen.se/globalassets/hyresvardar-faf-2027.pdf) har klassificerats. [Radregistret](data/urval.json) anger sida och kategori. Rad 1 är det första namnet efter rubrikerna. Totalsumman räknas inte.

| Steg | Antal |
|---|---:|
| Bostadsrättsföreningar | 291 |
| Privatpersoner | 194 |
| Samäganden utan urskiljbart bolag | 85 |
| Andra föreningar, stiftelser och samfund | 79 |
| Offentliga organisationer | 2 |
| Övriga poster utan identifierbart bolagsnamn | 2 |
| Rader prövade som bolag eller möjliga bolag | 724 |
| Granskningsposter efter sammanslagning på organisationsnummer | 716 |
| Därav högst 1,5 mkr | 84 |
| Därav utan verifierad omsättning | 48 |
| Därav osäker identitet | 21 |
| Därav bank eller försäkring, redovisas separat | 5 |
| Ingår i huvudanalysen | **558** |

Namn har jämförts med företagsregister, alternativa stavningar, äldre firmanamn, bankgirouppgifter och i vissa fall fastighetsbeteckningar i årsredovisningar. Listan saknar organisationsnummer. Matchningen kan därför innehålla fel. I samägda poster med ett tydligt bolag har bara bolaget prövats. Personnamn utanför bolagsnamnen har utelämnats.

Totalt 701 poster har en identifierad juridisk person eller en namngiven kandidat med postort. Ort avser registrerad postort vid uttaget, som kan avvika från säte och fastighetens kommun. Bland bolagen utan verifierad omsättning finns 28 kommanditbolag, 17 handelsbolag och tre avregistrerade aktiebolag. Inget belopp har satts till noll för att ett helt bokslut saknas. Banken och de fyra försäkrings- och pensionsbolagen har egna resultat- och balansmått i rapportens register. Deras intäkter är svåra att jämföra med nettoomsättning.

## Vilka år används?

Gränsen är strikt över 1 500 000 kr i det senaste identifierade bokslutet. Nettoomsättning används i första hand. I tre markerade fall har rörelsens omsättning använts. Siffrorna gäller hela den juridiska personen, även annan verksamhet än uthyrning. Koncernredovisning har inte använts som ersättning för saknade dotterbolagsuppgifter.

Senaste bokslutet slutar 2026 för 30 bolag, 2025 för 522, 2024 för 5 och 2023 för 1. Sex bolag är avregistrerade vid uttaget och finns med utifrån sina historiska bokslut. Årsfiltren avser bokslutets slutår. Tidigare år följer samma bolagsurval även när omsättningen då var lägre. Förkortade och förlängda perioder har inte räknats om. Treårsmedel och treårsmedian kräver tre observationer per mått. Om två räkenskapsår slutar samma kalenderår visar diagrammet det senaste bokslutet för det året.

555 bolag har tre bokslut, två har två och ett har bara ett. Av 1 670 bokslut finns omsättning, tillgångar och årets resultat för samtliga, långfristiga skulder för 1 664, EBITDA för 1 424 och räntekostnader för 1 528. 430 bolag har alla sex uppgifter i tre bokslut. Av 84 bolag utan EBITDA i sitt senaste bokslut har 46 samma registrerade koncernmoder, Einar Mattsson AB. Bortfallet är alltså koncentrerat och kan påverka sambanden.

## Definitioner

- **EBITDA** beräknas som rörelseresultat plus av- och nedskrivningar med redovisat tecken. Försäljningsvinster, övriga rörelseposter och koncerninterna poster kan påverka resultatet. I markerade fall har avskrivningsposten härletts ur skillnaden mellan separat publicerade EBITDA och EBIT. Om en extern uppgift motsvarar EBIT och avskrivningarna inte går att bekräfta visas den separat. Tabeller som uttryckligen visar noll för avskrivningar markeras i kortet.
- **EBITDA-marginal** är EBITDA delat med omsättningen. **ROE** är årets resultat delat med medelvärdet av ingående och utgående redovisat eget kapital när båda är positiva och föregående balansdag ansluter till perioden. Se även [ett exempel på nyckeltalsdefinitioner](https://storage.mfn.se/b806fdbc-7897-43ca-ab57-a41a28a8752f/scandbook-delarsrapport-2026-q3.pdf#page=18).
- **Belåning** i huvuddiagrammet är långfristiga skulder dividerat med omsättning. Det omvända måttet visas som procent. Långfristiga skulder omfattar även koncernlån. En nolla där betyder inte säkert att bolaget saknar lån.
- **Skuldsättningsgrad** är summan av kortfristiga och långfristiga skulder delad med redovisat eget kapital. Avsättningar och obeskattade reserver ingår inte. Skuld genom bokförda tillgångar är ett separat mått. Fastigheternas marknadsvärden ingår inte.
- **Ränta / skuld** jämför årets räntekostnader och liknande poster med utgående långfristiga skulder. Räntan kan avse både kort och lång finansiering och skulden kan ha ändrats under året. Därför visas också ränta i relation till alla skulder. Vid negativt finansnetto och en osäker nolla i räntetabellen lämnas räntan tom. Finansnettot används aldrig som räntekostnad.
- En kvot kräver känd täljare och positiv nämnare. Varje medelvärde avser bolagens enskilda värden. En kvot av totalsummor skulle väga större bolag tyngre.

## Hur stabilt är sambandet?

Varje rad jämför långfristiga skulder genom omsättning med EBITDA-marginal om inget annat anges. Spearman mäter samband i rang med genomsnittsrang vid lika värden. Pearson mäter linjärt samband. Båda använder enbart observationer med båda värdena.

| Urval eller mått | Par | Spearman ρ | Pearson r |
|---|---:|---:|---:|
| Senaste bokslut | 473 | 0,147 | 0,033 |
| Aktiva bolag | 468 | 0,147 | 0,033 |
| Fastighetsbransch, SNI 68 | 442 | 0,118 | 0,030 |
| Bostadsuthyrning, SNI 68201 | 412 | 0,142 | 0,030 |
| Kända tolvmånadersperioder | 471 | 0,152 | 0,033 |
| Utan balansberäknad lång skuld, även noll | 440 | 0,153 | 0,031 |
| Positiva av- och nedskrivningar | 462 | 0,159 | 0,082 |
| Utan de fyra lägsta och fyra högsta marginalerna | 465 | 0,161 | 0,122 |
| Ett medianpar per känd koncern eller annan juridisk person | 348 | 0,135 | 0,033 |
| Treårsmedian per bolag | 459 | 0,155 | 0,148 |
| Förändring från äldsta till senaste tolvmånadersbokslut | 453 | −0,177 | −0,053 |
| Förändring i lång skuld / tillgångar mot förändring i marginal | 453 | 0,016 | −0,066 |
| Förändring i lång skuld i kronor mot förändring i marginal | 453 | −0,025 | −0,011 |
| Lång skuld / omsättning mot EBITDA / tillgångar | 473 | −0,380 | −0,209 |
| Lång skuld / tillgångar mot EBITDA / tillgångar | 473 | −0,093 | −0,127 |
| Skulder / eget kapital mot ROE | 546 | −0,111 | −0,517 |
| Lång skuld / tillgångar mot ROE | 544 | −0,065 | −0,068 |
| Skulder / eget kapital som belåningsmått | 469 | 0,279 | −0,002 |
| Lång skuld / tillgångar som belåningsmått | 473 | 0,127 | −0,026 |
| Omsättning / lång skuld som x-axel | 392 | −0,216 | −0,011 |

Vid förändringsjämförelsen beräknas senaste minus äldsta värdet för vart och ett av de två måtten. Tre tolvmånadersbokslut med kompletta par krävs. Det svagt negativa sambandet inom bolag försvinner när skuld sätts i relation till tillgångar eller mäts i kronor. Ändrad omsättning påverkar båda kvoterna. Skillnader i fastighetsbestånd, underhåll, koncernfinansiering och redovisningsprinciper kan också påverka jämförelsen.

I jämförelsen av samma 464 bolag i rapporten och översikten krävs både EBITDA-marginal, ROE och skuld per omsättningskrona. Därmed ändras inte urvalet när lönsamhetsmåttet växlar.

Koncernkontrollen använder medianvärdet på varje axel för bolag med samma kända koncernmoder. När moderuppgift saknas får bolaget en egen observation. Det är ingen konsolidering. Många bolag delar ägare och är inte oberoende. Inga kausala slutsatser eller signifikanstester görs.

## Underlag och kontroll

[Genomsyn](https://genomsyn.se/api) och [Starkabolag](https://www.starkabolag.se/) är huvudkällor. Bolagsfakta, Ratsit, Hitta, Merinfo, Allabolag och offentliga årsredovisningar ger kompletteringar. Claude användes för bland annat klassificering, namnkontroller och granskning av årsredovisningar. Boksluten har sammanställts och kontrollerats maskinellt. Vissa kompletteringar bygger på sökutdrag. Originalhandlingar har inte verifierats för varje rad. Länkarna finns i respektive bolagskort och i CSV-filerna.

I tre bolags senaste bokslut är lång skuld en uppskattad restpost efter eget kapital, reserver, avsättningar och avrundad kort skuld. För 33 ytterligare bolag är lång skuld noll enligt balansens övriga poster inom avrundning. Uppskattningarna är märkta. Använd årsredovisningen vid beslut om ett enskilt bolag.

[Bolagsfilen](data/bolag.json) innehåller bokslutsuppgifter i kronor och i förekommande fall en fjärde balansdag för ingående eget kapital. [Beräkningarna](analys.py) kan upprepas från detta uttag. CSV-filerna är exporterade från rapporten med semikolon som fältavgränsare, decimalkomma och procent angivna i procentenheter. JSON använder andelstal. Källdokumenten och den lokala insamlingen ingår inte.
