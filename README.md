# Health Kits

Lists of what is in every kit you keep, from a first aid box to a wildfire go
bag: how much is there, when it expires, how fast it gets used, and what to buy
again. Built on the python-webserver template (Starlette, encrypted SQLite,
link login, API keys, MCP, Docker).

## Run it

```bash
scripts/run.sh          # sets up .venv, starts the server, prints the URL
scripts/login.sh        # a login link for the owner
docker/run.sh           # the same app in its container
```

For plain `http://localhost`, set `server.secure_cookies` to `false` in
`config/config.yaml`. Every setting is described in `config/defaults.yaml`.

## What it does

- **Kits** start empty, from a starter kit, or from an import. A kit is private
  to its maker until it is shared with chosen people, to look at or to change.
- **Stock** is kept in lots, so two boxes with different dates are tracked
  apart. Using an item takes from the lot that expires first.
- **The use rate** is learned from what was used in the last 180 days, once
  there are two uses at least 14 days apart, or typed in by hand.
- **Reorder** lists what to buy across all kits: at or below the reorder level,
  about to run out, or about to expire. What several kits need is one row, with how many
  in all and for each kit: the same product, or the same name where one does not say which
  product it is. The app never buys anything.
- **Find in stores** opens a search for an item at Amazon, Walmart, Target, Costco,
  CVS or Walgreens. The app itself asks the stores nothing and shows no prices.
- **Import** reads CSV, Excel, pasted text, saved Amazon, Walmart, Target and Costco pages, Amazon's
  order history, public Amazon and Walmart list links, and this app's own export. Files are read
  in the browser. The item names are sent to be sorted; the rest only for the rows you keep. An import can be undone.
- **Pictures** of items from Amazon, Walmart, Target and Costco show in the rows; press one to see it larger.
  The server fetches them from the store's image host, by the picture a list or
  saved page shows, or by Amazon's product number. Where Amazon has none by number, the
  server reads the product's page once, at most one page a second, and keeps the picture's id on the item.
- **Sorting** puts each imported row in the kit it fits, or suggests a new kit for
  it, unless you pick one kit for the whole list. You can change any row before
  saving. It goes by the kits' names and items and by word lists; no outside
  service is asked. An item can be moved to another kit later.
- **The calendar address** (Account screen) puts expiration and run-out dates in
  a calendar app. Anyone who has the address can read the item names.

A store may refuse to show a list to a server, and Walmart gives one only the first 20 items. The app says so and does not work
around it: save the page from a browser and import that file instead. Target and Costco
lists always come that way (saved as Webpage, Complete): neither shows one without a sign-in. Costco warehouse receipts, which link to no product, are not read.

## Where things are

| Path | What |
|---|---|
| `app/kits/stock.py` | The stock rules: status, use rate, run-out date, what to buy |
| `app/kits/stores.py` | Fetches public Amazon and Walmart lists, and product pictures from all four stores, and nothing else |
| `app/kits/sorting.py` | Which kit an imported item belongs in |
| `app/kits/calendar.py` | The calendar feed |
| `app/models/kits.py` | Kits and their items |
| `app/routes/kit*.py`, `app/routes/calendar.py` | The API |
| `config/kit_templates.yaml` | The starter kits, with their sources |
| `config/kit_topics.yaml` | The kinds of supplies sorting knows, and their words |
| `config/language.yaml` | Every text on the screen |
| `static/js/kit_import_parse.js` | Reads every import format |

The API reference is `config/api.md`, and the MCP tools are in `config/mcp.md`.
`scripts/api_docs.sh` rewrites both after a route changes.

## Starter kits

The lists are a starting point, not medical advice. They draw on the sources
named in each kit, though not every item comes from one. Shelf lives are typical
figures; the date printed on the package is the one that counts.
