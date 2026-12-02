# Výsledky testovacích otázok

Model: `hf.co/google/gemma-4-12B-it-qat-q4_0-gguf:latest` · 2026-11-30 23:27 · chunkov v indexe: 472


## 1. [ontológia] Aké druhy zamestnancov pracujú v cukrárni?

- pojmy z ontológie: Cukraren, Employee
- nájdené zdroje: sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.52 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.51 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.60 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.47 (0.02); sk_SPPK_francuzske_dezerty.pdf s.1 (0.02)
- čas: 22 s

V našej cukrárni pracujú nasledovné druhy zamestnancov: cukrár, pokladník, manažér a pekár (ontológia).

---
Zdôvodnenie:
- Ontológia definuje rôzne typy zamestnancov ako pod类 (PastryChef, Cashier, Manager, Baker) k hlavnej entitete Employee.


## 2. [ontológia] Aké platobné metódy môže zákazník použiť?

- pojmy z ontológie: Customer, PaymentMethod
- nájdené zdroje: sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.60 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.52 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.67 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.69 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.44 (0.02)
- čas: 15 s

Zákazník môže použiť platbu kartou alebo platbu v hotovosti (ontológia).

---
Zdôvodnenie:
- Ontológia definuje "platba kartou" a "platba v hotovosti" ako druhy "spôsob platby".
- Ontológia uvádza, že objednávka má presne jeden "spôsob platby".


## 3. [ontológia] Kto pripravil cheesecake a koľko stojí?

- pojmy z ontológie: Cheesecake
- nájdené zdroje: —
- čas: 0 s

**Cheesecake** stojí **6,50 €**, hmotnosť 450 g, pripravuje: Anna (ontológia).


## 4. [ontológia] Aké druhy koláčov (Cake) cukráreň ponúka?

- pojmy z ontológie: Cukraren, Cake
- nájdené zdroje: sk_zoznam_alergenov.pdf s.11 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.27 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.4 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.15 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.7 (0.02)
- čas: 17 s

Naša cukráreň ponúka nasledovné druhy koláčov (torta / koláč): čokoládová torta, cheesecake, ovocná torta a mrkvová torta (ontológia).

---
Zdôvodnenie:
- Ontológia definuje tieto štyri výrobky ako poddruh Cake (torta / koláč).


## 5. [ontológia] Čo musí obsahovať každá objednávka?

- pojmy z ontológie: Order
- nájdené zdroje: sk_Luigi_Dolci_katalog_2026.pdf s.7 (0.02); sk_zoznam_alergenov.pdf s.2 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.3 (0.02); sk_zoznam_alergenov.pdf s.11 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.3 (0.02)
- čas: 32 s

Každá objednávka musí obsahovať aspoň jeden výrobok, presne jeden spôsob platby a presne jedného zákazníka (ontológia). Okrem toho je objednávka spracúvaná presne jedným zamestnancom (ontológia).

---
Zdôvodnenie:
- Ontológia definuje Order (objednávka) ako entitu, ktorá obsahuje Product (výrobok), má PaymentMethod (spôsob platby) a Customer (zákazník).
- Ontológia uvádza, že objednávka je spracúvaná Employee (zamestnanec).


## 6. [ontológia] Koľko stojí tiramisu?

- pojmy z ontológie: Tiramisu
- nájdené zdroje: —
- čas: 0 s

**Tiramisu** stojí **5,90 €**, hmotnosť 400 g (ontológia).


## 7. [dokumenty] Z čoho sa vyrába zmrzlina?

- pojmy z ontológie: IceCream
- nájdené zdroje: sk_Zmrzlina.pdf s.1 (0.02); sk_Zmrzlina.pdf s.3 (0.02); sk_Zmrzlina.pdf s.2 (0.02); sk_Zmrzlina.pdf s.3 (0.02); sk_Zmrzlina.pdf s.3 (0.02)
- čas: 22 s

Zmrzlina sa vyrába z mlieka, smotany / šľahačky, cukoru a vajec (ontológia). V dokumentoch sa spomínajú aj ďalšie zložky ako kukuričný sirup, vanilkový koncentrát, sušené nízkotočné mlieko, rastlinné stabilizátory a emulgátory [sk_Zmrzlina.pdf, s. 3].

---
Zdôvodnenie:
- Zloženie podľa ontológie obsahuje mlieko, smotanu / šľahačku, cukor a vajcia.
- Úryvok z dokumentu uvádza ďalšie ingrediencie ako kukuričný sirup, vanilkový koncentrát, sušené nízkotočné mlieko a stabilizátory/emulgátory.


## 8. [dokumenty] Ako sa vyrába čokoláda z kakaových bôbov?

- pojmy z ontológie: Chocolate, Cocoa
- nájdené zdroje: sk_Cokolada.pdf s.1 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.4 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.3 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.4 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.2 (0.02)
- čas: 34 s

Výrobok je vyrábaný zo zrniek tropického kakaového stromu Theobroma cacao [sk_Cokolada.pdf, s. 1]. Výsledným produktom na výrobu čokolády je kakaová hmota, ktorá sa podľa presných receptúr upravuje na trhové druhy vysokej kvality [sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 3]. Pri spracovaní sa v miešačke komponenty zmiešajú pri teplote 40 až 50°C a potom putujú do stroja na predvalcovanie, kde sa rozdrvia na čiastočky s veľkosťou 0,2 mm [sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 3].

---
Zdôvodnenie:
- Čokoláda je vyrábaná zo zrniek tropického kakaového stromu (úryvok sk_Cokolada.pdf).
- Výrobou čokolády je kakaová hmota upravovaná podľa presných receptúr (úryvok sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 3).
- Proces zahŕňa miešanie komponentov pri teplote 40 až 50°C a následné predvalcovanie na čiastočky veľkosti 0,2 mm (úryvok sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 3).


## 9. [dokumenty] Ako sa temperuje čokoláda a pri akých teplotách?

- pojmy z ontológie: Chocolate
- nájdené zdroje: sk_SPPK_cokolada_temperovanie_pralinky.pdf s.5 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.6 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.5 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.6 (0.02); sk_SPPK_cokolada_temperovanie_pralinky.pdf s.6 (0.02)
- čas: 30 s

Čokoládu možno temperovať pomocou mikrovlnnej rúry (rozpúšťanie na 45°C, následné zníženie na 28 – 30°C), vo vodnom kúpeli (nesmie byť nádoba s vodou väčšia ako nádoba s čokoládou), na kameni (2/3 rozpustenej čokolády na 45°C vylejeme na kameň a miešame do znáženia na 28°C, potom pridáme zvyšnú 1/3) alebo pomocou špeciálnych temperovacích zariadení [sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 5, 6]. Iný spôsob uvádza aj nahrievanie a miešanie na 35 – 27 °C [sk_SPPK_cokolada_temperovanie_pralinky.pdf, s. 6].

---
Zdôvodnenie:
- Dokument popisuje štyri konkrétne spôsoby temperovania (mikrovlnná rúra, vodný kúpel, kameň, zariadenia) a uvádza príslušné teploty.
- V texte sa spomína aj alternatívny rozber teplôt 35 – 27 °C pri nahrievaní a miešaní.


## 10. [dokumenty] V akom pomere sa mieša čokoláda a smotana pri príprave ganache?

- pojmy z ontológie: Chocolate, Cream
- nájdené zdroje: sk_SPPK_ganache.pdf s.3 (0.02); sk_SPPK_ganache.pdf s.2 (0.02); sk_SPPK_ganache.pdf s.2 (0.02); sk_SPPK_ganache.pdf s.1 (0.02); sk_SPPK_ganache.pdf s.3 (0.02)
- čas: 24 s

Pomer čokolády a smotany pri prípave ganache závisí od jej účelu a druhu použitej čokolády: ako glazúra sa zvyčajne používa pomer 1:1, na plnenie koláčov alebo výrobu čokoládových hľuzoviek pomer 2:1, a pri použití bielej a mliečnej čokolády je štandardný pomer 3 diely čokolády na 1 diel smotany [sk_SPPK_ganache.pdf, s. 2].

---
Zdôvodnenie:
- Dokument uvádza rôzne pomery podľa účelu (glazúra 1:1, plnka/hľuzovieky 2:1).
- Dokument špecifikuje pomer 3:1 pre bielu a mliečnú čokoládu.


## 11. [dokumenty] Ktoré sú najznámejšie francúzske dezerty?

- pojmy z ontológie: Dessert
- nájdené zdroje: sk_SPPK_francuzske_dezerty.pdf s.2 (0.02); sk_SPPK_francuzske_dezerty.pdf s.1 (0.02); sk_SPPK_francuzske_dezerty.pdf s.1 (0.02); sk_SPPK_francuzske_dezerty.pdf s.1 (0.02); sk_SPPK_francuzske_dezerty.pdf s.1 (0.02)
- čas: 22 s

Najznámejšie francúzske dezerty sú: Gurmánska káva, Calisson, Clafoutis, Creme brulée, Palacinka, Dampfnudel, Madlenka, Makronky, Mousse, Opera, Paris– Brest, Profiteroly, Tartaletka a Choux Choux [sk_SPPK_francuzske_dezerty.pdf, s. 2].

---
Zdôvodnenie:
- Informácia je priamo uvedená v zozname pod nadpisom "Najznámejšie francúzske dezerty" v dokumente sk_SPPK_francuzske_dezerty.pdf na strane 2.


## 12. [dokumenty] Ako sa pripravuje piškótový korpus?

- pojmy z ontológie: —
- nájdené zdroje: sk_SPPK_francuzske_dezerty.pdf s.3 (0.02); sk_SPPK_francuzske_dezerty.pdf s.4 (0.02); sk_iCukraren_zlozenie_a_alergeny.pdf s.1 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.8 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.30 (0.02)
- čas: 29 s

Piškótový korpus sa pripravuje pomocou bieliek a dvoch tretín cukru vyšľahaných na tuhý sneh, pričom žĺtky a jednu treтину cukru sa vymiešajú s vodou. Obidve peny sa spolu zľahka spojia, pridá preosiatá múka s citrónovou kôrou a výsledná hmota sa rozotrie na plech pokrytý papierom [sk_SPPK_francuzske_dezerty.pdf, s. 4]. Plát sa upečí pri teplote 200 °C počas 7 – 10 minút [sk_SPPK_francuzske_dezerty.pdf, s. 4].

---
Zdôvodnenie:
- Dokument sk_SPPK_francuzske_dezerty.pdf, s. 4 obsahuje konkrétny postup prípravy piškótového korpusu (šľahanie bieliek a žĺtkov, miešanie s múkou a pečenie).
- V dokumente sú uvedené aj potrebné suroviny pre tento korpus (vajcia, cukor, voda, múka, citrónová kôra).


## 13. [recepty] Ako sa pripravuje Sacherova torta a aká glazúra sa na ňu používa?

- pojmy z ontológie: Cake
- nájdené zdroje: sk_Sladke_recepty_zo_Slovenska.pdf s.8 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.7 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.7 (0.02); sk_iCukraren_zlozenie_a_alergeny.pdf s.7 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.4 (0.02)
- čas: 40 s

Sacherova torta sa pripravuje takto: vajíčka sa oddelí a bielka vyšľahajú na tuhý sneh, do ktorého sa postupne pridáva cukor. Z masla a práškového cukru sa vymieša pena, do ktorej sa pridajú žĺtky, pár kvapiek vanilkového extraktu a rozpustená čokoláda; do tejto peny sa jemne pridávajú bielkový sneh a preosiatá múka. Cesto sa naleje do vymastenej, múkou vysypanej formy a pečí pri 180 °C po 20 minútach, následne dopečie pri 160 °C cca 30 až 40 minút. Vychladnutý korpus sa napotreje teplou marhuľovou marmeládou, polovička sa spojí a celá torta sa poleje čokoládovou glazúrou [sk_Sladke_recepty_zo_Slovenska.pdf, s. 7]. Na tortu sa používa Sacher glazúra, ktorú si pripravíte z ohriatej smotany (na 70 °C) nalejatejnej na čokoládu až do rozpustenia [sk_Sladke_recepty_zo_Slovenska.pdf, s. 7].

---
Zdôvodnenie:
- Postup prípravy a zloženie glazúry sú uvedené v časti RECEPT Sacherova torta v dokumente sk_Sladke_recepty_zo_Slovenska.pdf na strane 7.


## 14. [recepty] Ako sa pečú vanilkové rožky?

- pojmy z ontológie: Croissant, Vanilla
- nájdené zdroje: sk_Sladke_recepty_zo_Slovenska.pdf s.11 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.12 (0.02); sk_Zmrzlina.pdf s.3 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.12 (0.02); sk_Sladke_recepty_zo_Slovenska.pdf s.16 (0.02)
- čas: 32 s

Na doske zhnetiete všetky suroviny (280 g hladkej múky, 70 g práškového cukru, 210 g HERA/PERLA, 100 g mletých vlašských orechov, 1 vajce, štipka prášku do pečiva) do cesta, ktoré necháte v chlade odležať. Zo studeného cesta tvarujete rožky a pečiete vo vyhriatej rúre pri 220 °C 8 až 10 minút na papieri na pečenie [sk_Sladke_recepty_zo_Slovenska.pdf, s. 11]. Po vybratí z rúry rožky opatrne (ešte teplé) obaľujete vo vanilkovom cukre [sk_Sladke_recepty_zo_Slovenska.pdf, s. 12].

---
Zdôvodnenie:
- Postup a suroviny pre Vanilkové rožky sú uvedené v dokumente sk_Sladke_recepty_zo_Slovenska.pdf na stranách 11 a 12.
- Odpoveď kombinuje postup z úryvku s konkrétnym zoznamom surovín z časti RECEPT.


## 15. [odbor cukrár] Aké hygienické zásady musí dodržiavať cukrár pri práci?

- pojmy z ontológie: PastryChef
- nájdené zdroje: sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.4 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.10 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.14 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.36 (0.02); sk_SPPK_zaverecna_skuska_cukrar_2025.pdf s.22 (0.02)
- čas: 29 s

Cukrár pri práci musí dodržiavať zásady HACCP a BOZP pri sanitačných prácach, akožto je uvedené v pokynoch [sk_SPPK_zaverecna_skuska_cukrar_2025.pdf, s. 10] a [sk_SPPK_zaverecna_skuska_cukrar_2025.pdf, s. 22]. Okrem toho je potrebné dodržiavať technologické postupy, hygienu a sanitáciu [sk_SPPK_zaverecna_skuska_cukrar_2025.pdf, s. 10; sk_SPPK_zaverecna_skuska_cukrar_2025.pdf, s. 22].

---
Zdôvodnenie:
- Dokumenty na stranách 10 a 22 výslovne uvádzajú dodržiavanie zásad HACCP a BOZP pri sanitačných prácach.
- V týchto istých dokumentoch sa spomína povinnosť dodržiavať technologické postupy, hygienu a sanitáciu.


## 16. [zloženie] Z čoho sa skladá čokoládová plnka a aké alergény obsahuje?

- pojmy z ontológie: Chocolate
- nájdené zdroje: sk_iCukraren_zlozenie_a_alergeny.pdf s.1 (0.00)
- čas: 10 s

Čokoládová plnka sa skladá z mascarpone, šlahačka, cukor, pravá belgická čokoláda Callebaut (kakaová masa; cukor; kakao s nízkym obsahom tuku; emugátor: sójový lecitní ; aróma: prírodná vanilka) [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 1]. Alergény: mlieko.

**Presné údaje z dokumentov:**

**Čokoládová plnka** [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 1]
- Alergény: **mlieko**
- Zloženie: mascarpone, šlahačka, cukor, pravá belgická čokoláda Callebaut (kakaová masa; cukor; kakao s nízkym obsahom tuku; emugátor: sójový lecitní ; aróma: prírodná vanilka)


## 17. [katalóg] Aké cheesecaky ponúka Luigi Dolci?

- pojmy z ontológie: —
- nájdené zdroje: sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.00); sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.00); sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.00); sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.00); sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.00)
- čas: 17 s

Cheesecake Jahoda [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Speculoos [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Nocciola [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Pistácia [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Cookies & Cream [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Slaný karamel [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Doppio Cioccolato [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
Cheesecake Lesné plody [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]

**Presné údaje z dokumentov:**

- Cheesecake Jahoda, 1 300 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Speculoos, 1 200 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Nocciola, 1 500 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Pistácia, 1 200 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Cookies & Cream, 1 300 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Slaný karamel, 1 300 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Doppio Cioccolato, 1 300 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]
- Cheesecake Lesné plody, 1 500 g [sk_Luigi_Dolci_katalog_2026.pdf, s. 5]


## 18. [katalóg] Na koľko porcií je torta od Luigi Dolci a ako dlho vydrží zmrazená?

- pojmy z ontológie: Cake
- nájdené zdroje: sk_Luigi_Dolci_katalog_2026.pdf s.2 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.2 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.3 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.6 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.4 (0.02)
- čas: 24 s

Každá torta je predkrájaná na 12 rovnakých porcií [sk_Luigi_Dolci_katalog_2026.pdf, s. 2]. Pri −18 °C vydržia torty a cheesecaky 12 mesiacov od výroby [sk_Luigi_Dolci_katalog_2026.pdf, s. 2].

---
Zdôvodnenie:
- Počet porcií je uvedený v úryvku na strane 2 katalógu ako 12 rovnakých porcií.
- Trvanlivosť v mrazničke pri -18 °C je tiež uvedená na strane 2 katalógu ako 12 mesiacov od výroby.


## 19. [katalóg + ontológia] Ktoré produkty obsahujú tiramisu a mascarpone?

- pojmy z ontológie: Tiramisu, Product, Mascarpone
- nájdené zdroje: sk_iCukraren_zlozenie_a_alergeny.pdf s.8 (0.02); sk_iCukraren_zlozenie_a_alergeny.pdf s.1 (0.02); sk_iCukraren_zlozenie_a_alergeny.pdf s.9 (0.02); sk_iCukraren_zlozenie_a_alergeny.pdf s.5 (0.02); sk_Luigi_Dolci_katalog_2026.pdf s.5 (0.02)
- čas: 45 s

Produkty, ktoré obsahujú v zložení ingrediencie tiramisu (v rámci popisu alebo názvu) a mascarpone, sú: Tiramisu pohár [sk_Luigi_Dolci_katalog_2026.pdf, s. 5], Mascarpone malinová torta [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 5], Tiramisu kocka [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 8], Mascarpone jahodová torta [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 9] a Mascarpone mango , malina [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 9].

---
Zdôvodnenie:
- Tiramisu pohár obsahuje v popise "krém tiramisu" a je súčasťou kategórie tiramisu.
- Mascarpone malinová torta, Mascarpone jahodová torta a Mascarpone mango , malina majú v zložení výslovne uvedený mascarpone.
- Tiramisu kocka má v názve "Tiramisu" a v zložení výslovne uvedený mascarpone.

## 20. [mimo domény] Koľko stojí pizza margherita?

- pojmy z ontológie: —
- nájdené zdroje: —
- čas: 0 s

Tento produkt v ponuke našej cukrárne nie je.


## 21. [cena – nie je v ponuke] Koľko stojí Sacherova torta?

- pojmy z ontológie: Cake
- nájdené zdroje: —
- čas: 0 s

Tento produkt v ponuke našej cukrárne nie je.


## 22. [alergény] Aké alergény má orechová plnka?

- pojmy z ontológie: Nuts
- nájdené zdroje: sk_iCukraren_zlozenie_a_alergeny.pdf s.1 (0.00)
- čas: 4 s

mlieko, orechy [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 1]

**Presné údaje z dokumentov:**

**Orechová plnka** [sk_iCukraren_zlozenie_a_alergeny.pdf, s. 1]
- Alergény: **mlieko, orechy**
- Zloženie: mascarpone, šlahačka, cukor, pravá belgická čokoláda Callebaut (kakaová masa; cukor; kakao s nízkym obsahom tuku; emugátor: sójový lecitní ; aróma: prírodná vanilka), orechy
