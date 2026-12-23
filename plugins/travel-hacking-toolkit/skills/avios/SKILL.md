---
name: avios
description: Avios across Iberia Club, British Airways, Qatar Privilege Club, Aer Lingus and Finnair. Iberia off-peak pricing, Combine Avios rules, cheapest paths in from Esfera, Livelo and Amex NL MR, reading Seats.aero qatar results as a stand-in, Iberia infant and child pricing, Iberia Madrid to Fortaleza, and Finnair Plus fixed chart for LATAM flights (6,000 Avios one way for any domestic Brazil flight). Use for any Iberia, BA or Avios award, including AMS to Fortaleza via MAD, and for any LATAM flight inside Brazil.
category: loyalty
summary: Avios and Iberia Club. Off-peak pricing, Combine Avios, cheapest paths in, Qatar stand-in, MAD-FOR, Finnair fixed chart for LATAM Brazil.
api_key: None (Seats.aero source qatar as stand-in)
---

# Avios (Iberia first)

One currency across Iberia Club, British Airways, Qatar, Aer Lingus, Vueling, Finnair. Account and link data lives in `data/avios-family.json`. For this user the point is **Iberia metal, Madrid to Fortaleza**, with Avios moved into Iberia by the cheapest path.

Every fact has a confidence level. Never fill a price from memory. Mark gaps UNVERIFIED.

## Iberia pricing

- Iberia Club (renamed from Iberia Plus in June 2025) prices its **own flights by distance, with peak and off-peak** dates. A devaluation of roughly 19% landed in June 2025. LIKELY. Source: https://princeoftravel.com/points/iberia-club/
- **Partner awards (BA, etc.) booked with Iberia use BA pricing, no off-peak.** So Iberia Avios are best used on Iberia metal.
- Iberia publishes its peak calendar. Check it on iberia.com. The exact page and the Fortaleza peak dates are **UNVERIFIED**. Use the booking calendar view and read the price for the actual date.
- Booking window about 360 days. Cancelling an Iberia award costs about EUR 25 per ticket, free for Iberia Platino. LIKELY (two secondary sources agree; the post below says per ticket, the older source per booking). For a family, assume per ticket.
- Iberia metal surcharges are far lower than BA's. Taxes are paid in cash on top. Convert with `scripts/fx.py`.
- Iberia runs periodic discount weeks (10 to 20% off Iberia-operated awards) and Esfera to Iberia bonuses. Check `bonificadas` first. Example found: promotion to 2027-03-18 travel, ended 2026-09-23. Source: https://www.melhoresdestinos.com.br/milhas/iberia-voos-avios-20-desconto-set26

## Madrid to Fortaleza (key route)

Iberia launched MAD-FOR in January 2026 on the A321XLR (3 weekly, 4 from March 2026). LIKELY. Source: https://aviacionaldia.com/en/2026/01/iberia-launches-new-madrid-fortaleza-route-with-airbus-a321xlr.html

Observed award prices (one way, Avios, taxes extra). **These are dated promo or alert prices, not a chart.** Re-check live:

| Cabin | Observed | Source and date | Confidence |
|---|---|---|---|
| Economy | from 13,600 (Sept 2026 discount) | https://www.melhoresdestinos.com.br/milhas/iberia-voos-avios-20-desconto-set26 | LIKELY |
| Economy | from 16,000 (Nov to Dec dates, Feb 2026 article) | https://www.melhoresdestinos.com.br/milhas/passagens-iberia-madri-fev26 | LIKELY |
| Business | 34,000 to 40,500 (about USD 121 taxes in one example) | https://pontospravoar.com/alerta-passagens-ppv-classe-executiva-iberia-madri-partir-34000-avios/ | UNVERIFIED |
| Economy FOR to MAD | 16,000 off-peak | Huil Tavares post, 2026-12-01 (see "Brazil departures" below) | LIKELY |
| Business FOR or REC to MAD | 40,500 off-peak | Huil Tavares post, 2026-12-01 | LIKELY |

The Fortaleza off-peak vs peak price is **UNVERIFIED**. Two sources now agree on 16,000 economy and 40,500 business as the off-peak floor.

**Other Brazilian gateways to Madrid on Iberia metal** (one way, Avios, taxes extra; Huil Tavares post, 2026-12-01, UNVERIFIED):

| Route | Economy | Business | Note |
|---|---|---|---|
| Recife to Madrid, nonstop | 16,000 + USD 73 | 40,500 | 9 seats seen on 8 and 10 Feb 2027 (Carnaval), cited as Seats.aero on 2026-12-01 |
| São Paulo or Rio (GIG) to Madrid | 20,000 off-peak (USD 78 taxes on GRU in Carnaval 2027) | 50,500 off-peak | GIG space seen on 28 Sep 2027 |
| São Paulo to Ibiza via Madrid | 23,500 | | Iberia on both legs |
| Within Europe | from 3,500 | | has had a 40% off promo |

Recife prices in the same band as Fortaleza, so it is a second Northeast gateway for AMS to FOR (REC to FOR by LATAM domestic, 6,000 Finnair Avios, see below). Confirm Iberia still flies REC to MAD with `wikipedia-airports` before relying on it. Iberia itself is not a Seats.aero source, so the post's Seats.aero figure likely came from the `qatar` or `american` source: price it on iberia.com.

For AMS to FOR, the AMS to MAD leg is separate: Iberia, KLM, Vueling, Transavia or cash. Alternatively Iberia sells AMS-MAD-FOR on one award. Search the full itinerary on iberia.com.

## Finnair Plus: LATAM flights inside Brazil

Finnair Plus prices LATAM-operated flights on a **fixed chart**, while LATAM Pass prices its own flights dynamically. On expensive domestic dates (GRU–FOR in high season, last-minute) the fixed price can win by a wide margin. Data lives in `data/avios-family.json` under `finnair_latam_chart`.

| LATAM Brazil, one way, per person | Economy | Business | Confidence |
|---|---|---|---|
| Domestic Brazilian flights | 6,000 | 14,000 | VERIFIED |
| Brazil to South America | 13,000 | 20,000 | LIKELY |
| Brazil to Central and North America | 28,500 | 74,500 | LIKELY |
| Brazil to Europe | 33,500 | 90,000 | LIKELY |

Source: finnair.com partner award page, checked 2026-11-25. Taxes extra in cash. Re-check the page before transferring.

**When to use it:** any LATAM flight inside Brazil, including the domestic leg of AMS–FOR via GRU or the positioning leg of a trip from Fortaleza. Always price LATAM Pass for the same flight (`latam-pass` skill) and compare the R$ cost of 6,000 Avios with the LATAM Pass miles at their cost basis.

**How to book:**
1. Find LATAM saver space first in **Iberia Club or BA** search (award space is shared across partners). Seats.aero does not show LATAM domestic space.
2. Move enough Avios into Finnair Plus **before** asking. Since about November 2026 the chat agent only checks partner space when the balance already covers the award. LIKELY.
3. Ask the Finnair Plus **chat** (English) or phone to book it. LATAM awards can't be booked on finnair.com. Ticketing happens within a day.

**Rules (finnair.com terms, VERIFIED unless marked):**
- Price is per person, one way or round trip. LATAM-operated flights only, no mixing two partners on one award.
- Mixed cabins price at the highest cabin. Change and cancellation fees apply. No waitlist.
- Connections must be the first possible flight, no stopovers. Whether a connecting domestic itinerary (e.g. GRU–BSB–FOR) is still one 6,000 award is **UNVERIFIED**. Ask the agent to price the full itinerary.
- **Business:** a July 2026 test found LATAM business space that Iberia and BA could book but Finnair could not. Plan on economy. UNVERIFIED.
- **Children and infants:** no child discount published. Infant pricing on LATAM through Finnair is **UNVERIFIED**. Ask the agent before moving Avios for a party with a lap infant.
- **Cancellation:** EUR 50, free within 24 hours of booking when the flight is 7 or more days away. UNVERIFIED (Huil Tavares post, 2026-12-01).
- **Iberia also books LATAM domestic** with Avios at partner (distance) pricing, including in high season when booked early (same post, no price given, UNVERIFIED). Finnair's fixed 6,000 is probably lower on long domestic legs like GRU–FOR. Price both before moving Avios.

**Getting Avios into Finnair Plus** (`cheapest_paths_into_finnair`):

| From | Path | Source points per Avios | Confidence |
|---|---|---|---|
| Rove | Rove to Finnair direct 1:1 | 1.0 | LIKELY |
| Amex NL MR | MR to BA 5:4, then BA to Finnair combine | 1.25 | UNVERIFIED |
| Esfera | Esfera to Iberia 2:1, then Iberia to BA to Finnair combine | 2.0 | LIKELY |
| Livelo | Livelo to Qatar 3:1, then Qatar to BA to Finnair combine | 3.0 | LIKELY |

The combine rules above apply (1:1, matching names, 30-day account age). Open the Finnair Plus account early so it clears the 30-day rule before you need it.

## Brazil departures on the other Avios programs

From an Instagram carousel by @huiltavaresfilho (Huil Tavares), "Avios não é só British", 2026-12-01. It cites Seats.aero on 2026-12-01 for the Brazil and London routes, and Head for Points, Passageiro de Primeira and the programs' own sites for the rest. All **UNVERIFIED** (single secondary source). Re-check on the program's site before moving points.

**British Airways from Brazil: taxes are tiny.** BA's usual heavy surcharges do not show on departures from Brazil:

| Route (one way) | Avios | Taxes | Note |
|---|---|---|---|
| GRU to London, nonstop, economy | 38,500 | USD 13 | BA246, Feb 2027 |
| GRU to London, premium economy | 55,000 | USD 13 | several dates |
| GIG to London, nonstop, premium economy | 55,000 | USD 12 | BA248, Jan and Feb 2027 |
| GRU or GIG to London, business (Club Suite) | 110,000 | USD 12 to 13 | |
| UK domestic from London | 10,000 | about USD 5 | |
| GRU to Madrid on Iberia, booked with BA | 20,000 | USD 78 | Carnaval 2027 |

The low taxes are for Brazil departures only. The London to Brazil direction is not covered and normally carries BA surcharges and UK APD. Lap infant on BA: 10% of the adult Avios price.

**Qatar Privilege Club** (Livelo's path in, 3:1):
- Qsuite business from Brazil from 70,000 one way, off-peak. Doha to London Qsuite from 42,500 one way, off-peak.
- First prices at the business rate when first is only on the shortest segment of the trip.
- Cash + Avios is available. **Privilege Deals:** monthly award promos up to 25% off.
- JetBlue awards: Mint US to Europe 78,000, US domestic economy 9,500 (already in `award-sweet-spots`).

**Finnair Plus partner chart beyond LATAM** (one way, economy / business): Cathay from Hong Kong to China, Taiwan, Philippines 11,000 / 18,000; Cathay within Asia, Middle East, India 22,000 / 55,000; Cathay Asia to Europe or South Africa business 72,500, first 110,000; Cathay Asia to the Americas or South Pacific business 85,000, first 120,000; Qantas within Australia and Australia to New Zealand 13,000 / 22,500; Australia or NZ to Tahiti 15,000 / 35,000; Australia or NZ to Asia 25,000 / 65,000.

**Cancellation fees** (per person unless noted):

| Program | Fee | Confidence |
|---|---|---|
| Iberia | EUR 25 per ticket, free for Platino | LIKELY |
| British Airways | GBP 35, Avios refunded | UNVERIFIED |
| Qatar | USD 25 until 24h before departure, USD 100 from 24h to 3h before | UNVERIFIED |
| Finnair | EUR 50, free within 24h of booking if the flight is 7+ days out | UNVERIFIED |
| Aer Lingus | EUR 42.50, until 24h before departure | UNVERIFIED |

For a family this is the cost of a wrong guess: a party of four on Qatar inside 24 hours is USD 400.

The same post says Avios are bookable on 35 airlines (American, Alaska, LATAM, Cathay, JAL, Qantas, JetBlue, Malaysia, Royal Air Maroc and others) and also used by Vueling and Loganair. Which program reaches which carrier is in `partner-awards` and `alliances`.

## Availability: Seats.aero `qatar` as stand-in

- Iberia is **not on Seats.aero**. Qatar Privilege Club is, and Qatar can book oneworld partners, so Qatar results hint at space on Iberia-operated flights. Treat as a **hint, not proof**: LIKELY at best. Always confirm on iberia.com with the calendar view.
- Qatar does not show Iberia's off-peak price. Price only from Iberia's own page.
- Qatar results do not hide seat counts for the party reliably. Mark "3 seats unverified" (see `seats-aero`).

## Getting Avios into Iberia

From `data/avios-family.json` and `data/transfer-partners.json`:

| From | Cheapest path | Cost in source points per Avios | Confidence |
|---|---|---|---|
| Esfera | Esfera to Iberia direct, 2:1, starting amount 15,000 | 2.0 | LIKELY |
| Livelo | Livelo to Qatar 3:1, then Qatar to BA to Iberia (combine) | 3.0 (direct to Iberia is 3.5) | LIKELY |
| Amex NL MR | MR to BA 5:4, then BA to Iberia combine | 1.25 (direct to Iberia is 1.5) | UNVERIFIED |

- Combine is free, ratio 1:1. **First name, surname and email must be identical on both accounts**, and date of birth too where both have it. A mismatch blocks the link (VERIFIED for Finnair, LIKELY for the others). One post adds phone number (UNVERIFIED, @samuelpassagenstop, 2026-12-23). Register every Avios account with the same details from the start. Account must be at least 30 days old to move Avios out. **One 2026 source says Avios combined into Iberia are locked for 90 days. UNVERIFIED, conflicts with the data file.** Plan 3 months ahead, or test with a small amount early. Source: https://princeoftravel.com/points/iberia-club/
- Transfers into BA/Qatar and the combine take time. Iberia has **no holds** (`award-holds`), so move the Avios first only after confirming space and the combine timing, and buy only what the award needs.
- Always check `bonificadas` for an Esfera to Iberia bonus. Esfera at 2:1 plus a bonus is usually the cheapest Avios.
- **Compare against the cost basis.** The cost of an Avios is the source currency cost basis times the ratio.

## Sending Avios to another person (EUR 10 via Finnair)

Finnair Plus sends Avios to any other Finnair Plus member for a **flat EUR 10**, whatever the amount. BA charges GBP 50 per transfer of up to 60,000. Use it to bring two people's Avios together for one award.

**Path:** sender's BA (or other Avios program) to the sender's own Finnair Plus (free, 1:1), then Finnair Shop to the other person's Finnair Plus (EUR 10), then the other person's combine to BA, Iberia or Qatar (free, 1:1).

| Rule | Confidence |
|---|---|
| EUR 10 online in Finnair Shop. EUR 20 through customer service. | VERIFIED |
| Sender must have been a Finnair Plus member for 90 days to do it online. Newer members can use customer service. | VERIFIED |
| Not possible to a Finnair Plus Junior account. | VERIFIED |
| Finnair sets no limit per transfer or on how often, but a member can buy or receive at most 200,000 Avios per calendar year in total. Whether member transfers count toward that is unclear, so check before moving more. | LIKELY |
| Moving Avios does not restart the 18-month expiry clock. Check that the receiving account has recent activity. | UNVERIFIED |

Before paying the EUR 10, check two cheaper answers: booking the award for the other person straight from the holder's account (`data/family-booking.json`), and free pooling (below). Open each person's Finnair Plus account early, because of the 90 days.

Sources: https://www.finnair.com/us-en/frequently-asked-questions/finnair-plus/can-i-transfer-avios-to-someone-else--1905260 and https://www.headforpoints.com/2026/06/30/how-to-transfer-avios-to-another-person-2/ (both read as search extracts on 2026-12-23, not the full pages). First seen in Instagram @samuelpassagenstop, 2026-12-23, https://www.instagram.com/p/DhShK_OlDbl/, which gives the EUR 10 fee without naming Finnair.

## Pooling

Iberia Family Account (2 to 7 members) and BA Household (up to 7, same address) are in `data/avios-family.json`. LIKELY. Sources: https://www.headforpoints.com/2026/02/06/iberia-club-family-account/

## Infants and children

From `data/family-booking.json`:
- **Infant under 2:** 10% of the adult Avios price, economy only. Add through the Iberia app, the website blocks it. UNVERIFIED.
- **Child 2 to 11:** no published Avios child discount found. **UNVERIFIED.** Cash child discounts vary by fare. Check the booking engine breakdown.

## Output

Per option: Avios per person and for the family, taxes in R$, source currency cost to buy those Avios, R$ per milheiro against cost basis, whether the price is peak or off-peak, and whether availability was confirmed on iberia.com or only hinted by Qatar.
