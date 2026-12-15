# Závěrečné porovnání algoritmů

## Zadání
Cílem úlohy je experimentálně porovnat 10 variant čtyř optimalizačních algoritmů na třech funkcích benchmarku **GNBG** (Generalized Numerical Benchmark Generator): **f9**, **f19** a **f21**. Všechny tři funkce mají dimenzi $D = 30$ a prohledávaný prostor $[-100, 100]^D$. Porovnávané algoritmy:
1. **GA (real-valued)** – populace 50 jedinců, elitismus 10 %, pořadová selekce, jednobodové křížení a Gaussova mutace se $\sigma$ rovnou 10 % rozsahu a pravděpodobností $1/D$ na gen,
2. **DE** (všechny tři verze, $NP = 30$, $F = 0.5$, $CR = 0.8$) – **DE/rand/1/bin**, **DE/best/1/bin** a **jDE**, kde má každý jedinec vlastní $F$ a $CR$ (začínají na 0.5 a 0.9), s pravděpodobností $\tau_1 = \tau_2 = 0.1$ se náhodně změní ($F \in [0.1, 0.9]$, $CR \in [0, 1]$) a nová hodnota se ponechá jen po úspěšném kroku,
3. **PSO** (všechny tři verze, $NP = 30$, maximální rychlost 20 % rozsahu) – **w 0.8→0.3, c = 2, star** (setrvačnost $w$ klesá lineárně podle spotřebovaných ohodnocení), **w = 0.7, c = 1.496, star** a **w = 0.7, c = 1.496, ring** (nejlepší z okolí ±3 částice),
4. **SOMA** (všechny tři verze, $NP = 10$, $PathLength = 3$, $Step = 0.11$, $PRT = 0.1$) – **All-To-Random**, **All-To-Best** a **All-To-All**.

Každý algoritmus optimalizuje každou funkci **31krát** (nezávislé běhy, každý s vlastním generátorem náhodných čísel). Běh končí po vyčerpání rozpočtu **500 000 ohodnocení** (f9) nebo **1 000 000 ohodnocení** (f19 a f21), nebo dosažením rozdílu od optima menšího než $10^{-8}$. Jako chyba se bere $|f(x) - f(x^*)|$. Účelová funkce se vyhodnocuje po dávkách (populacích) a dávka se na konci rozpočtu nebo v okamžiku dosažení prahu ořízne, takže se nikdy nespotřebuje víc ohodnocení, než kolik je rozpočet. Souřadnice mimo prohledávanou oblast se u GA ořežou, u DE a SOMA se nahradí náhodnou hodnotou z oblasti a u PSO se částice mimo oblast neohodnocují. Pro rychlost se používá vektorizovaná verze funkce GNBG, kterou program před spuštěním porovná s oficiální implementací (relativní rozdíl nejvýš $3 \cdot 10^{-14}$). Algoritmy mají různý počet generací a iterací, proto se průběh optimalizace zaznamenává v 1000 stejně rozmístěných bodech podle **počtu ohodnocení** a ten je i osou x v grafech.

## Spuštění

```bash
python main.py
```

Program spustí 31 běhů všech 10 algoritmů na třech funkcích GNBG a do složky `results/` vygeneruje konvergenční grafy `f9_srovnani.png`, `f19_srovnani.png` a `f21_srovnani.png`, statistické výsledky `statistiky_gnbg.csv`, počty úspěšných běhů `uspesnost_gnbg.csv`, výsledky všech jednotlivých běhů `vsechny_behy_gnbg.csv` a tabulky v Markdownu `tabulky_gnbg.md`. Surová data každého běhu se ukládají do vlastního souboru `results/<funkce>/<algoritmus>/runNN.npz`, například `results/f9/jde/run00.npz` (celkem 930 souborů ve 30 složkách). Soubor obsahuje pole `evals` (osa x), `best` (nejlepší chyba v těchto bodech), `err`, `fes` a `seconds`. Složky algoritmů se jmenují podle jejich názvu (např. `jde`, `de_rand_1_bin`, `soma_all_to_best`), u PSO jsou to `pso_star_1` (w 0.8→0.3, c = 2, star), `pso_star_2` (w = 0.7, c = 1.496, star) a `pso_ring` (w = 0.7, c = 1.496, ring).

Kód je rozdělený na `main.py` (nastavení experimentu, spouštění běhů), `gnbg.py` (benchmark GNBG a počítání ohodnocení), `results_io.py` (ukládání výsledků, statistiky, tabulky, grafy) a `algorithms.py` (implementace algoritmů). Potřebné knihovny jsou `numpy`, `scipy` a `matplotlib`, soubory `f9.mat`, `f19.mat` a `f21.mat` leží ve složce `GNBG-Python`.


## Shrnutí výsledků

### Tabulkové výstupy

#### Srovnání algoritmů
Tabulka uvádí statistiky chyby $|f(x) - f(x^*)|$ na konci běhu (minimální, maximální, průměrná hodnota, medián a směrodatná odchylka) napříč 31 běhy. Chyba je hodnota po vyčerpání rozpočtu, nebo po dosažení prahu $10^{-8}$. Kompletní data se generují do souboru `statistiky_gnbg.csv`. Globální optimum každé funkce má chybu 0.

| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Sm. odchylka |
|---|---|---:|---:|---:|---:|---:|
| f9 | GA: Real Gauss Mut. | 0.0007229 | 0.002144 | 0.0012 | 0.001127 | 0.0004076 |
| f9 | DE/rand/1/bin | 30.3 | 602.8 | 197.3 | 167.4 | 127.6 |
| f9 | DE/best/1/bin | 904.8 | 4847 | 1980 | 1847 | 852.6 |
| f9 | jDE | 5.008e-09 | 9.961e-09 | 8.712e-09 | 9.303e-09 | 1.248e-09 |
| f9 | PSO: w 0.8->0.3, c=2, star | 394 | 1941 | 1183 | 1166 | 452.1 |
| f9 | PSO: w=0.7, c=1.496, star | 834.2 | 2244 | 1435 | 1464 | 362.3 |
| f9 | PSO: w=0.7, c=1.496, ring | 448.3 | 1538 | 1025 | 1015 | 250 |
| f9 | SOMA: All-To-Random | 3.175e-05 | 55.14 | 5.48 | 0.4083 | 12.44 |
| f9 | SOMA: All-To-Best | 11.45 | 317.5 | 66.25 | 48.08 | 59.8 |
| f9 | SOMA: All-To-All | 5.472e-05 | 29.42 | 4.216 | 0.6782 | 6.895 |
| f19 | GA: Real Gauss Mut. | 1648 | 2.631e+04 | 1.415e+04 | 1.333e+04 | 5834 |
| f19 | DE/rand/1/bin | 7.536e-09 | 682.1 | 589.7 | 682.1 | 201.8 |
| f19 | DE/best/1/bin | 3741 | 1.533e+04 | 9413 | 9526 | 3325 |
| f19 | jDE | 9.997e-09 | 1636 | 633.3 | 682.1 | 271.9 |
| f19 | PSO: w 0.8->0.3, c=2, star | 4.276 | 1.934e+04 | 2828 | 746.7 | 4439 |
| f19 | PSO: w=0.7, c=1.496, star | 6895 | 2.127e+04 | 1.254e+04 | 1.307e+04 | 3923 |
| f19 | PSO: w=0.7, c=1.496, ring | 37.3 | 1.445e+04 | 4167 | 2647 | 3616 |
| f19 | SOMA: All-To-Random | 3435 | 1.492e+04 | 8783 | 8832 | 3015 |
| f19 | SOMA: All-To-Best | 2643 | 2.007e+04 | 1.016e+04 | 1.03e+04 | 3996 |
| f19 | SOMA: All-To-All | 2077 | 1.917e+04 | 1.035e+04 | 9951 | 3686 |
| f21 | GA: Real Gauss Mut. | 6.92 | 94.18 | 22.34 | 12.15 | 24.11 |
| f21 | DE/rand/1/bin | 5 | 5.004 | 5 | 5 | 0.00074 |
| f21 | DE/best/1/bin | 52.93 | 105.9 | 73.64 | 72.81 | 13.46 |
| f21 | jDE | 5 | 8.185 | 5.27 | 5 | 0.7073 |
| f21 | PSO: w 0.8->0.3, c=2, star | 5 | 6.074 | 5.217 | 5.002 | 0.3215 |
| f21 | PSO: w=0.7, c=1.496, star | 11.96 | 79.04 | 29.42 | 22.6 | 17.94 |
| f21 | PSO: w=0.7, c=1.496, ring | 5 | 8.659 | 5.559 | 5.289 | 0.7716 |
| f21 | SOMA: All-To-Random | 5.003 | 13.14 | 6.926 | 6.748 | 1.815 |
| f21 | SOMA: All-To-Best | 5.698 | 22.82 | 10.45 | 7.882 | 4.881 |
| f21 | SOMA: All-To-All | 5 | 6.366 | 5.217 | 5 | 0.4119 |

Práh $10^{-8}$ splnil **jDE na f9** (31 z 31 běhů, po 68 321 až 87 907 ohodnoceních, průměrně 78 079), na f19 **DE/rand/1/bin** (3 z 31 běhů, po 70 776, 76 691 a 90 345 ohodnoceních) a **jDE** (1 z 31 běhů, po 152 311 ohodnoceních). Na f21 ho nedosáhl žádný algoritmus ani v jediném běhu a ostatní algoritmy ho nedosáhly ani na f9 a f19. Průměrný počet ohodnocení v `uspesnost_gnbg.csv` zahrnuje i neúspěšné běhy, které spotřebují celý rozpočet (např. DE/rand na f19: 910 897). Počty úspěšných běhů všech algoritmů jsou v `uspesnost_gnbg.csv`.

#### Pořadí algoritmů
Tabulka uvádí pořadí algoritmů podle průměrné chyby na každé funkci (1 = nejlepší) a součet pořadí (menší je lepší).

| Algoritmus | f9 | f19 | f21 | Součet |
|---|---:|---:|---:|---:|
| jDE | 1 | 2 | 4 | 7 |
| DE/rand/1/bin | 6 | 1 | 1 | 8 |
| SOMA: All-To-All | 3 | 8 | 2 | 13 |
| PSO: w 0.8->0.3, c=2, star | 8 | 3 | 3 | 14 |
| SOMA: All-To-Random | 4 | 5 | 6 | 15 |
| PSO: w=0.7, c=1.496, ring | 7 | 4 | 5 | 16 |
| SOMA: All-To-Best | 5 | 7 | 7 | 19 |
| GA: Real Gauss Mut. | 2 | 10 | 8 | 20 |
| DE/best/1/bin | 10 | 6 | 10 | 26 |
| PSO: w=0.7, c=1.496, star | 9 | 9 | 9 | 27 |

Na f21 mají SOMA All-To-All a PSO (w 0.8->0.3, star) prakticky shodný průměr (obě 5.217, rozdíl až ve čtvrté platné číslici). Při řazení podle mediánu se pořadí uprostřed tabulky mírně změní, první dva a poslední dva algoritmy zůstávají stejné.

#### Testované funkce
Tabulka uvádí parametry použitých instancí. Všechny tři funkce jsou ve 30 dimenzích a mají hranice $[-100, 100]$, komponenty f19 a f21 jsou navíc otočené (rotační matice), f9 je plně separabilní. Pro každou funkci tabulka udává počet komponent, rozpočet (maximální počet ohodnocení účelové funkce) a hodnotu globálního optima.

| Funkce | Komponent | Rozpočet | Optimum |
|---|---:|---:|---:|
| f9 | 1 | 500 000 | −884.736 |
| f19 | 5 | 1 000 000 | −5000 |
| f21 | 5 | 1 000 000 | −50 |


### Obrázkové výstupy
Konvergenční křivky zobrazují vývoj průměrné nejlepší chyby v závislosti na počtu ohodnocení (500 000 u f9, 1 000 000 u f19 a f21). Každá křivka je průměr z 31 běhů. Osa y je logaritmická. Běh, který skončil dosažením prahu, má dál konstantní (nejlepší) hodnotu, proto křivka jDE na f9 končí na hodnotě těsně pod $10^{-8}$.

<img src="results/f9_srovnani.png" alt="Konvergenční graf pro funkci f9" width="70%">

*Obrázek 1: Průměrný konvergenční graf pro funkci f9.*

<img src="results/f19_srovnani.png" alt="Konvergenční graf pro funkci f19" width="70%">

*Obrázek 2: Průměrný konvergenční graf pro funkci f19.*

<img src="results/f21_srovnani.png" alt="Konvergenční graf pro funkci f21" width="70%">

*Obrázek 3: Průměrný konvergenční graf pro funkci f21.*


## Závěr
Z výsledků je vidět, že pořadí algoritmů se mezi funkcemi mění, ale nejlépe dopadly **jDE** (součet pořadí podle průměrné chyby 7) a **DE/rand/1/bin** (8). Nejhůř dopadly PSO se star topologií a $w = 0.7$ (27), DE/best/1/bin (26), GA (20) a SOMA All-To-Best (19). Žádný algoritmus není nejlepší všude: jDE je s obrovským náskokem nejlepší na f9, ale na f19 a f21 je jeho průměrná chyba horší než u DE/rand, který je naopak na f9 až šestý. GA je na f9 druhý, ale na f19 poslední. Kritérium $10^{-8}$ splnil jDE na f9 (31 z 31 běhů), DE/rand na f19 (3 z 31) a jDE na f19 (1 z 31), na f21 žádný algoritmus.

**f9.** Na funkci f9 (jedna komponenta, velmi členitý povrch) je nejlepší jDE, který dosáhl prahu ve všech 31 bězích po 68 321 až 87 907 ohodnoceních z 500 000 (průměrně 78 079). Druhý je GA s průměrem $1.2 \cdot 10^{-3}$, který se ve všech 31 bězích dostal pod $2.2 \cdot 10^{-3}$ a podle grafu ještě klesal, takže by s větším rozpočtem pravděpodobně práh splnil. Následují SOMA All-To-All (4.2) a All-To-Random (5.5), jejichž výsledky jsou ale velmi rozptýlené: medián je 0.68 a 0.41, pod 1 skončilo 17 a 18 běhů z 31, ale nejhorší běhy mají 29 a 55. All-To-All začíná podle grafu pomaleji a All-To-Random předběhne někdy mezi 100 000 a 150 000 ohodnoceními. Zbylé algoritmy skončily na chybách v desítkách až tisících. DE/best, PSO s $w = 0.7$ (star i ring) a SOMA All-To-Best se podle grafu přestaly zlepšovat v prvních zhruba 50 000 ohodnoceních, PSO ($w$ 0.8→0.3) klesalo zhruba do poloviny rozpočtu a DE/rand (průměr 197) klesá pomalu až do konce.

**f19.** Na funkci f19 (5 komponent) se globální optimum podařilo najít i některým algoritmům: DE/rand ve 3 z 31 běhů (po 70 776, 76 691 a 90 345 ohodnoceních) a jDE v 1 z 31 (po 152 311), přičemž další dva běhy jDE skončily v oblasti globálního optima s chybou 0.024 a 54.1. Všech 31 běhů DE/rand skončilo v optimu některé komponenty: kromě 3 globálních skončily 2× na lokálním optimu s chybou 529.6, 1× na 580.1, 5× na 600.1 a **20× (65 %) na 682.1**, tedy na nejhorším z nich. jDE skončil na 682.1 (± 0.4) v 15 bězích a ostatní běhy se zastavily u dalších lokálních optim nebo v jejich okolí (chyby 530.4 až 713.2), jeden běh na 1636.4. Průměr DE/rand (590) je lepší než průměr jDE (633), medián je u obou 682.1. Oba algoritmy podle grafu klesnou na hodnoty kolem 600 už v prvních zhruba 30 000 až 50 000 ohodnoceních a pak se průměr skoro nemění. Ostatní algoritmy končí většinou na chybách v řádu tisíců až desítek tisíc, tedy hůř než minimum kterékoli komponenty (529.6). Výjimkou je PSO ($w$ 0.8→0.3), které je třetí (průměr 2828, ale medián jen 747, 21 z 31 běhů pod 1000 a jeden běh s chybou 4.3, tedy v oblasti globálního optima) a jehož křivka klesá až do konce rozpočtu, a PSO ring (průměr 4167, medián 2647, jeden běh 37.3 a 8 běhů pod 1000). Mezi třemi variantami SOMA jsou průměry 8783 až 10 350, nejhorší jsou GA ($1.4 \cdot 10^4$) a PSO star s $w = 0.7$ ($1.25 \cdot 10^4$).

**f21.** Na funkci f21 (5 komponent) nenašel globální optimum nikdo (žádný z 310 běhů nemá chybu pod 4.99). Chyba 5 je přesně minimum druhé nejlepší komponenty (−45 proti −50) a na ní skončila většina konvergujících běhů (s tolerancí 0.05): DE/rand ve všech 31 (průměr 5.0002, nejhorší běh 5.004), jDE ve 22, SOMA All-To-All v 21, PSO ($w$ 0.8→0.3) v 18 a PSO ring ve 13 z 31 běhů. U jDE skončilo 9 běhů nad 5.05 (až 8.2), což se u DE/rand nestalo. SOMA All-To-All a PSO ($w$ 0.8→0.3) mají prakticky shodný průměr (5.217) a podle grafu k němu docházejí pomalu, až kolem 700 000 ohodnocení, zatímco DE/rand je u hodnoty 5 už po zhruba 20 000. Nejhůř dopadly DE/best (73.6, uvízl podle grafu hned na začátku), PSO star s $w = 0.7$ (29.4) a GA (22.3).

**Využití rozpočtu.** DE/rand a jDE zkonvergují na f19 a f21 podle grafů v prvních zhruba 30 000 až 100 000 ohodnoceních z 1 000 000 a zbytek rozpočtu už nic nezlepší. Úspěšné běhy DE/rand na f19 přitom skončily po 70 776 až 90 345 ohodnoceních, tedy v prvních 10 % rozpočtu. U několika pomalejších algoritmů (GA na f9, PSO $w$ 0.8→0.3 na f19) naopak křivka klesá až do konce rozpočtu, takže s větším rozpočtem by se pravděpodobně dál zlepšovaly.

**Shrnutí.** Na f9 rozhoduje samoadaptace parametrů: jDE vyřešil všech 31 běhů a žádný jiný algoritmus ani jeden. Na f19 a f21 jsou lokální optima jen o málo horší než globální, takže rozhoduje hlavně to, do kterého optima algoritmus zkonvergoval. Globální optimum na f19 našly jen DE/rand (3 z 31) a jDE (1 z 31) a na f21 nikdo (globální komponenta je tam zjevně těžko dosažitelná, pravděpodobně má malou oblast přitažlivosti). Průměr na těchto multimodálních funkcích silně závisí na tom, do kterého lokálního optima běh spadne (DE/rand na f19: průměr 590, medián 682.1; PSO $w$ 0.8→0.3: průměr 2828, medián 747), proto je v tabulce i medián, minimum a maximum. Pořadí uprostřed tabulky se při řazení podle mediánu mírně mění, první dva a poslední dva algoritmy zůstávají stejné. Výsledky pocházejí z 31 běhů s jednou sadou náhodných čísel.