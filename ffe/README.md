# FF&E Studio — procurement & schedule app for interior designers

One place for everything an interior designer buys for a client: items by room with sample photos,
suppliers, orders and payments, boxes and shipments by room, and the client-facing Furniture & Fixture Schedule PDF — all from the
same data, entered once.

## What it does

| Area | What you get |
|---|---|
| Projects | One per client project. USD/CNY rate, budget, delivery address, status. |
| Lists | `/p/<id>/lists` (project menu → **Lists**): the project's own **categories** (in the order the schedules print them, each with its **extra to order** %, the allowance Buying adds), **units** (each marked bought in whole units or not), **payment types**, **containers** (CBM they take, payload kg; LCL and Air always offered) and **defaults** (deposit % when a shop's terms say nothing, days ahead the Tracker warns, days before the ready date the balance is asked, the CBM below which boxes go LCL). Add, rename (every item, payment or shipment that uses the name follows), reorder, delete (one still in use first moves its items to another entry: that is also how to merge). A new project starts from the standard lists or a copy of another project's; **Add what is missing** copies what another project has. An Excel import adds a category or unit the project lacks (the preview names it). Every form, filter, import, sort, PDF and Claude auto-fill reads these lists. |
| Rooms & areas | Codes (GF-KIT …) used on every item, box and label. Once an entry is marked on the plan, the Rooms page and the item list filtered by it show it **zoomed in on the plan** with its item dots (numbered like the item codes; a dot jumps to the item), and page one of its checklist PDF is that same zoomed view. Each entry is a **room** (a space you furnish) or an **area** (a zone that still carries items: entrance, corridors, stairs, balconies, carport, whole house); areas list after rooms and count separately ("10 rooms · 5 areas") on the Rooms page, the plan, the Overview and the PDFs. Kind is guessed from the name for entries the import creates (an existing entry keeps its kind unless the sheet has a Kind column) and for all entries on "Sort rooms & areas by name"; any entry can be switched. The Excel export writes the Kind column, so a re-import keeps hand-set kinds. Optional floor/wall areas for tiles. **Floors** are a list of their own at the top of the Rooms page (table `floors`): add one, rename it (its rooms and plans follow), reorder with arrows, **merge** one into another (everything moves, the name goes: fixes a typo or folds Roof into Second), delete an empty one; each is a floor of the house ("Ground floor") or a separate area (staff quarters, guest house: printed under its own name). Every Floor box on a room, a plan or the import is a dropdown of that list with "+ New floor…"; a name typed elsewhere joins the list, and "ground floor" is stored as the list spells it. |
| Items | Room, category (= schedule page), name, must-have spec, size, finish, the **preferred brand** (only when the design asks for one), qty, unit, status (To buy → Quoted → Ordered → Paid → Shipped → Received), photos from the phone camera. An item is the generic requirement: **no supplier, price or lead time is typed on it**; those come from the shop chosen for its room on the Buying page (a Buying panel on the item shows them, with **Open in Buying**). The Items page filters (**floor**, room, category, status, supplier; `floor` takes a floor name or `none` for whole-house items and matches like the plans, `items.item_query`) apply as soon as a dropdown is picked; a floor narrows the Room dropdown to its rooms and areas; the **search box** under them searches as you type in every field (name, code, spec, brand, size, finish, room, supplier, status, notes; every word must appear, in any order, `*` for anything), hides the other lines and says how many are shown, and Enter makes the words the `q` filter so Export and the address follow; it has three views that keep the filters: the **Grid** (the default: a photo card per product across its rooms, by category, with its size and finish, room or room count, quantity, a badge per status and the value), the **Table** (one line per room) and the **List** (one line per product across its rooms, with rooms, total quantity and value, suppliers, a count per status, and the status badge for an item in one room; `view=list`). `view=cards` still gives the old card per room. Table and Item list sort by any column heading (text A to Z, numbers smallest first, status in purchase order; again for the other way). To delete several at once, press **Select**, tick the lines (a box per line; the header box ticks all shown) and press **Delete selected**: the bar counts the ticks and the lines with photos, and a confirmation repeats the count. A filter only narrows the view and never deletes anything on its own. **Tick by codes** in the same bar takes a pasted list of item codes (any order, anything around them) and ticks those lines, saying which were not on the page. **Export** at the top gives the editable Excel of what the filter shows (`/p/<id>/export/items.xlsx` with the same `room`, `category`, `status`, `supplier`, `q` parameters, plus `floor`). |
| Items in several rooms | A new item can be ticked into several rooms at once (quick-pick chips tick all bedrooms, all bathrooms, a floor, all rooms or all areas in one tap; `Room.group` reads bedroom / bathroom from the name or the code) (one line per room, each with its own code, qty and status). **Photos are shared by every room's line of a product** (`services.photos_of`: the union of the lines' photos, one copy stored, `ItemPhoto.digest`, written with each photo and filled in for older ones in the background after each start, `PHOTO_PREPARE_AT_START`, or from Settings → Speed, so a picture stored once per room before this version shows once): added from any room's line or the item list, the same cover and gallery show everywhere, Make cover and Delete act for all rooms, and deleting a line moves its photos to the product's other rooms (`services.release_photos`); the files go only with the last line. An item's page has a checklist of the rooms that have it: tick a room to copy the item there, untick one to take it out (that room's line is deleted, after a confirmation). Its **Delete** asks which: **Delete from this room** or **Delete from all N rooms** (the product's every line, as the Item list's box does); a product left in no room leaves the Buy list, and a saved quotation that priced it marks the line **No rooms left in the design**. The same product across rooms is recognised by its **name, size and colour/finish together** (`services.product_key`; case, spacing and the x in a size do not matter; the preferred brand is shared, not identity): "Floor tiles" 1200x600 cream in twelve rooms is one product, the same name in 800x400 is another, so the Item list shows one line per variant and the name stays short ("Floor tiles", not the size or colour). The variants of one name and finish are a **family** (`services.family_key` / `families`, derived, never stored): the Item list, the Buying list and Compare shops show a family as one row or box with its variants under it (the sorter keeps a family's rows together: `data-fam-head` / `data-fam`). The name, size, finish and brand fields suggest the values already used (this project first) so spelling stays consistent. The name, category, spec, size, finish, preferred brand and unit are the product's: what a save changes on any room's line goes to every room that has it, and only what it changed (qty, status, notes and photos stay per room; shop and price come from Sourcing); **Save the changes to this room only** keeps a change on that line, and a new name, size or finish then makes it a product of its own. The item page lists every room with its own **quantity**, edited in the table. |
| Quick capture | Photo-first entry for showrooms: the camera opens, every photo is saved at once as a **draft** item (room/category optional), keep shooting. Drafts are completed later on the Drafts page (name, room, category, qty → item code generated) or discarded; a price seen in the shop goes on the Buying page as a quote. Drafts do not count in totals, PDFs, Excel or share links until they have a name. |
| Save from web | Pictures from any website (supplier catalogue, Pinterest pin, Taobao, 1688): paste a picture or page link on the item form or the Mood board page, or use the **Save to HBA** button from `/clip` (iOS Share-sheet Shortcut or Safari bookmarklet; the page also has a Paste button and remembers the last project) to clip the page's main picture into a project as a draft item or a mood-board image. Pictures are downloaded server-side, shrunk and stored like uploads. |
| Claude auto-fill | Optional. With `ANTHROPIC_API_KEY` set, a clipped product page becomes a draft with name, brand, size, finish, spec, category and room already filled in and the price the page shows written in the notes, for the quote (flagged "check it, then save"); the item form gets a **Fill in with Claude** button that fills empty fields from the cover photo and the source link in the notes. Without the key the app behaves as before. |
| Buying | `/p/<id>/buying`: every **product** once (the room lines with the same name, size and finish), with its **stage** (To source: no quote · Quoting: quotes, no shop chosen · Part sourced · Sourced: every room has its shop · Ordered: every room on a confirmed order · Paid: every room's order paid in full), totals (products, room lines with a shop, quotes, committed CNY/USD), stage tiles that filter, category and floor filters, live search. A product's page (`/p/<id>/buying/<product>`) shows what the design asks for, **what to order** (the rooms' quantities, plus an allowance only where one is set on a category or the product: none by default, rounded up to whole packs: m² or m per box, pieces per pack), the shops' **quotes** recorded on the spot (shop from the list or a new one by name, brand, model, price in CNY or USD, pack size, minimum order, lead time, photo, notes; the cheapest marked, each with what the whole order costs at its own pack size) and **purchases**: a quote is bought for **whole rooms** (all rooms without a shop, or ticked ones; a room another shop supplied moves), so a product can be split between shops room by room. A bought line takes the shop, price, brand bought and lead time and moves To buy → Quoted. Tabs: Products, **Orders**, **Tracker**, Purchase schedule. The **Purchase schedule** (`/p/<id>/buying/schedule`) reviews everything in the client schedule's look with shops and prices, filters (category, floor, stage, **market**: the shops' city or market), CNY/USD and browser print; its **PDF** (`/p/<id>/buying/schedule.pdf`, same filters) is the internal version, with the shops, the prices and the money by shop, to review with the team or take to one market. |
| Orders | **Packing** tab (`/p/<id>/orders?tab=packing`, `packing_plan.board`): boxes, m³ and kg of every confirmed order from its packing list, else its estimate from the shop's packing details or yours, never a quotation's figures (lines a list leaves out at their estimate; packing lists listed first), with the orders still waiting for packing details or a packing list; the **Container plan** on it (`container_plan.plan`: small orders LCL, every mix of the project's containers up to four with an LCL remainder, filled whole or split by product when `projects.plan_split`, balanced by volume and weight, ranked by `project_lists.rate` / `projects.lcl_rate` from the Lists page or a typical price ratio; products without figures allowed for by value, `?allow=0` leaves them out; `?opt=` picks an option; `POST /orders/plan/slot` pins an order, `orders.plan_slot`; `POST /orders/plan/split`; `POST /orders/plan/shipments` makes the planned shipments and sets `orders.shipment_id`, which `packing_list.apply` puts the order's boxes on). `GET /p/<id>/orders/<o>/quick` is the order's read-only quick view, opened on top of the Payments pages from any order number (`a[data-quick]`). An order can carry a short description (`orders.title`, `POST /p/<id>/orders/<o>/title` or the Details form) shown after its number: KH-026 · Tiles. `/p/<id>/orders` (a tab of Buying; drafts listed first with Edit and Confirm; ordering in stages: on a draft or a confirmed order a single room is kept for later with the × on its code (`POST /orders/<o>/rooms/<item>/remove`: it keeps the shop and price on a purchase on no order, `ordering.keep_for_later`), part of a quantity with **Keep … for later** on a line typed below what its rooms need (`POST /orders/<o>/later/<pu>`, `keep`: whole rooms first, then one room's line split, `ordering.keep_qty_for_later`; confirming such an order asks first), and the **Later** tab of the Orders page (`/p/<id>/orders?tab=later`; the default tab shows the drafts and confirmed orders) lists it per shop with a tick box per product and **Add to** each of the shop's orders not yet shipped (`ordering.unordered` → `orders`: drafts first, then confirmed ones, which ask first and then show Changed until The shop agreed), or **New order** (a new draft); a product already on the order stays one line, `ordering.add` merges by quote; a quote's purchase is only widened while it is on a draft (`buying.buy`), so a second round from the same quotation never lands on a confirmed order; the Tracker and the Budget page show what is kept for later; Rooms and quantities on a line shares its quantity out to rooms or adds a room, `POST /orders/<o>/allocate/<pu>`, and the order then orders what the rooms add up to; the Changes card lists what changed since the version first seen / confirmed / marked sent (`POST /orders/<o>/baseline`), room by room, and so do the PO PDF and `GET /orders/<o>/order.xlsx`; Find a cheaper option flags a product with a budget price per unit and a note without taking it off (`POST /p/<id>/buying/<product>/cheaper`: note, price, currency; Tracker line, `/buying?cheaper=1`), and a cheaper quote from another shop shows on the line; Rename shop under a quotation's or order's title (`POST /suppliers/<s>/rename`); an order's products sort by `?sort=` amount (default, highest first) / amount_asc / name / added, and its PO PDF follows): the orders by stage; choosing a shop for rooms on the Buying page puts them on that shop's **draft order** by itself (each quotation sheet is its own draft: a purchase from a sheet joins the draft already holding that sheet, else a new one; a shop with **One order for all its quotations** ticked on its supplier page, `Supplier.one_order`, uses its latest draft; a price typed by hand goes on the shop's latest draft; a draft emptied by moving its rooms to another shop goes when nothing was typed or paid on it), and what was taken off an order waits under **ready to order** (Draft · Deposit due · Balance due · Paid). An **order** is one shop's purchases, numbered per project (`KH-003`: the project's initials, numbers never reused), with the ready date, the deposit % (read from the supplier's payment terms, 30 % otherwise), terms, the shop's reference, **Deliver to** (the consolidation warehouse from Studio settings) and notes. An order's page (`/p/<id>/orders/<order>`) shows the money (total, deposit, paid, to pay), confirms it (`/confirm`, `/unconfirm`), takes products off or adds the shop's other purchases, records payments (`POST /orders/<o>/payments`: amount + `currency` CNY | USD chosen every time, stored in CNY at the project rate; `ordering.payment_warnings` refuses the same payment twice within a week, more than the order's total or a figure of the order in the other currency until confirmed with `sure=1`, which the page's confirmation sends; the Payments page's form, `POST /p/<id>/payments`, does the same with an order chosen) and gives the **purchase order PDF** (`/po.pdf`) and a **WeChat message** with the Chinese for each heading (copy, or share the PDF from a phone). Statuses follow: a confirmed order makes its rooms **Ordered**, paid in full **Paid** (`buying.settle`); a draft only lifts To buy to Quoted, so statuses set by hand before orders existed stay until the order is confirmed; Shipped and Received follow the boxes (see Shipping). Payments recorded to the shop on no order (before orders existed) are listed on the order and counted toward it when ticked (`/claim`). A change after confirming shows both totals until **The shop agreed**. |
| Tracker | `/p/<id>/buying/tracker`: a **Sourcing** card while products are unpriced (quotes per category, the ones still to price first and the fully quoted folded, budget left for the rest, Inquiry sheet links); Needs attention shows six lines and folds the rest; on a phone the shipment, shop and category tables become cards; Needs attention also warns of quotations expiring within 7 days, sheets read but not saved, categories with no quote; budget, estimated (chosen shops + the lowest quote for the rest), committed, ordered, paid and to pay with a bar against the budget; **needs attention** (orders past their ready date with money due, changed after confirming, deposits to pay, balances due before collection, ready this week, paid and waiting for collection, drafts, bought but on no order, products without a shop or a quote; shipments late or arriving within a week, boxes to receive on site, planned shipments due to sail, boxes waiting at the warehouse); products by stage, money and next ready date by shop, and by category; **Shipping**: the boxes by place and the shipments under way. |
| Suppliers | Contacts, WeChat, payment terms, what they supply; per project: on confirmed orders / paid / to pay, their orders with the PO of each, and **All their items (PDF)**. New shops can be added straight from a quote. |
| Payments | A payment is one transfer to a supplier (amount in the currency paid, receipt photo, reference) **shared between that supplier's orders** (`payment_allocations`: one row per order with its CNY share; `POST /p/<id>/payments` with `supplier_id` + `alloc_<order id>` in the currency paid, or `order_id` alone for the whole amount; the order page's form allocates it all to that order). What is not allocated is **credit** with the supplier, shown on the payment, by supplier and in the tiles; `GET/POST /p/<id>/payments/<pay>/allocate` changes the split (amounts in CNY) or gives credit to an order; the order page lists its shares with the transfer's receipt and takes a payment's credit with *Count the ticked credit toward* (`/orders/<o>/claim`). The page has tabs (`?tab=suppliers|orders|all`): one folded card per supplier (on orders, paid, credit, to pay; its orders and payments inside), to pay order by order, all payments; the form is its own page, `GET /p/<id>/payments/new?supplier=<id>`, its errors go back to it with the supplier. Older payments got one allocation to their order once at start (SchemaMark `payments.alloc.v1`). |
| Shipping: boxes | A shop's packing list (order page, Packing & stickers) gives each box's contents with quantities (`packing_list.in_box`: "Fan × 1", "Sofa (part 1 of 3)"), shown on the preview, stickers and packing list PDF. `/p/<id>/cartons` (**Shipping › Boxes**): one line per box with room code, "Box n of N", contents, the **items inside** (ticked from the room's lines, or codes typed), CBM, weight and **where it is**: at the shop, at the warehouse (since when), on a shipment (its stage and arrival) or received on site; tiles per place that filter, filters by shop, room, place and shipment, a bar to move the ticked boxes on (at the warehouse, put on a shipment or a new one, received on site, and back), and a page per box (`/p/<id>/cartons/<box>`) to change it. The shops list their boxes, ticking the items, on their **packing link** (no login), which shows where to deliver (the shop's latest order's Deliver to, else the studio's warehouse) and lets them delete a box until it is delivered. Labels (6 per A4) and the packing list as before. **The shop's packing list as an Excel round trip** (order page › *Packing & stickers*, confirmed orders): download `GET /p/<id>/orders/<o>/packing.xlsx` (the order's room lines, English + Chinese headings, yellow columns for the shop: box number — `3`, or `4-6` for one item over several boxes —, boxes, size, kg, notes), send it to the shop, upload what comes back (`POST /p/<id>/orders/<o>/packing`: a preview listing lines not packed, unknown codes, skipped numbers, missing sizes; `apply=1` saves), which replaces the order's boxes (refused once one has left the shop). Then `…/stickers.pdf` (A4, 6 per page, bilingual: "KH-002 · Box 3 of 12 / 第 3 箱 / 共 12 箱", room code large, contents, size and weight, shop and where to deliver) and `…/packing.pdf` (the order's 装箱单) go back to the shop to stick on and ship with. The Chinese is printed with a bundled subset of WenQuanYi Zen Hei (`app/static/fonts/CJK-subset.ttf`, GPL-2 with the font-embedding exception; rebuild with `tools/make_cjk_font.py` after adding Chinese words to a PDF). The supplier link now offers only lines on confirmed orders. **Packing estimate** (order page › *Packing estimate*, `packing_plan.py`): per product, the ordered quantity → boxes → m³ and gross kg, from the shop's packing details (`ProductPacking`, table `product_packing`), the designer's estimate (marked) or the quotation lines' CBM / weight (worked back to one box or one unit); missing products are listed, never guessed. `GET /p/<id>/orders/<o>/volume.xlsx` is the packing details Excel for the shop (bilingual; units per box or boxes per unit, box L × W × H or CBM, gross kg per box), `POST …/volume` previews the filled file (`apply=1` saves), `POST …/volume/<product>` saves or clears (`clear=1`) an estimate. **Shipments › Planned from the orders** totals every confirmed order: m³, kg, how it would travel and how full by volume and by weight. |
| Shipping: shipments | `/p/<id>/shipments`: what waits at the warehouse (by shop, volume, weight and what it fits: LCL below 12 CBM, else 20ft / 40ft / 40ft HC) with **Ship them: new shipment**, the boxes still at the shops with **Delivered to the warehouse**, and the shipments by stage (Planning · Loaded · At sea · Arrived · Delivered). A **shipment** (`/p/<id>/shipments/<s>`, numbered per project, numbers never reused) is a container, an LCL share or air freight: its steps (loaded, sailed, arrived, delivered: one press today or on a date, undo the last), the boxes by room with volume and weight against the container, container / seal / bill of lading / forwarder / vessel / ports / freight, the dates (ETD, ETA), receiving on site box by box, by room or all at once, and the **loading list PDF** (`/loading.pdf`: every box by room with ticks for loading and receiving), and the **shipping manifest** (`/manifest.pdf`, `/manifest.xlsx`, `manifest.py`: commercial invoice by category with HS code (`project_lists.code`, typed on the Lists page, else `manifest.suggest_hs`, marked *), quantity, packages, gross weight, CBM and USD value of the items the boxes name; packing list per box with its marks; parties `shipments.shipper / consignee / notify`, `incoterm`, `invoice_no` from the shipment's Shipping manifest card, defaults: the studio, the client at the project's address, FOB, `<initials>-SH<number>`). **Statuses follow the boxes:** a room line is **Shipped** once every box naming it is loaded, **Received** once every one is received on site; taking a box off, undoing the loading or a receipt, editing or deleting a box steps its lines back to what their order gives them. |
| Floor plans & drawings | Upload plan images or the architect's PDF drawing set on **Images & plans**. For a PDF the title block of every page is read once (`drawing_pages`): the page picker arrives with floor, sheet number and title filled in and the pages titled floor/roof/site plan pre-ticked; you confirm. Then each plan carries its floor and sheet reference. Tagged plans appear on the Rooms page (grouped by floor), on the client link, as page 1 of the room checklist and in the schedule by floor. Each plan also says what it **shows**: one sheet per floor is the **main plan** (the general floor plan) and carries the room boxes; furniture layout, electrical, plumbing, ceiling and flooring sheets with the same floor name are its **layers** (switch under the floor tabs on the Plan page). Images & plans names each plan's role (Main plan / Layer) and offers a one-press fix for plans filed as their own floor before layers existed ("Ground Electrical" → the electrical layer of Ground floor). The list of what a plan can show is yours: **Studio settings → Plan sheet types** (main plan, furniture layout, electrical & lighting, plumbing & sanitary, ceiling, flooring & tiles and windows & doors to start with) adds, renames, reorders and deletes sheet types, each with its kind and the words the page picker looks for in a drawing title, and says which sheet each category's items are read from in the PDFs. A **reference sheet** type (Windows & doors by default; a door schedule, joinery details) is not a plan of the floor: it shows drawings of the items, carries no room boxes and never stands in as a main plan. On such a sheet a dot ties a drawing to its item and the app cuts the drawing out as the item's picture (`ItemPhoto.source`); **Match drawings** (`/p/<id>/plan/match`) reads the references printed on a PDF page (F2-W07, D-03, W12), pairs them with the items whose notes, spec or name carry them, shows the pairs with their cut-outs, and places every ticked dot and picture on one confirmation. Drawings are a reference only: rooms and items are never created from them. |
| Interactive plan | **Plan** (`/p/<id>/plan`): the floor plan with a tappable box per room and a dot per item. One tab per floor of the project's floor list, in its order: a floor without a plan yet gets a dashed tab (`?floor=<name>`) that lists its rooms and areas with item counts and a link to add the plan; the side panel lists every room and area of the floor (placed or not) before a room is tapped; a floor with several sheets (main plan, furniture layout, electrical & lighting, plumbing & sanitary, ceiling, flooring & tiles: `ProjectImage.layer`) gets a **Sheet** switch. The **main plan** is the general floor plan of the floor and carries the room boxes; the other sheets borrow them (`drawings.pins_for`) until "Mark rooms" on such a sheet copies them for adjusting (`POST /plan/pins/copy`); item dots are per sheet. The title-block reader sets the layer from the title (electrical / plumbing / ceiling / flooring plans are pickable), the schedule prints each floor's main plan and a category's layer sheets before its table, the room checklist adds a page per other sheet the room has dots on. Tap a room and its items come up beside the plan (on a phone: in a bottom sheet) with counts, total and received, a status dropdown per item, Add item / Quick capture / list / checklist PDF for that room, and the room's own details to edit. Open an item from there and "Save" brings you back to the plan. **Item dots**: tap the pin on an item in the panel, then the spot on the plan where it goes; drag a dot to move it, tap a dot to open its room with the item highlighted, × removes it (`item_pins`, one per item per plan). The dot shows the item's photo (or its category letter) ringed in its status colour; an "Items" button hides and shows the dots. **Mark rooms** (`?mode=mark`): pick a room, drag a box over it; drag to move, pull the corner to resize, × removes. Boxes and dots are stored as fractions of the image (`room_pins`, one per room per plan) so they fit every screen. Floors switch with tabs; rooms not yet placed are listed under the plan. Zoom buttons (the full-size plan loads once you zoom in) and double-tap. Drawings stay a reference: marking a room or placing an item never creates rooms or items. |
| Documents (PDF) | Client FF&E schedule in the app's own look (bundled Inter and EB Garamond fonts, the app's palette; `pdf/theme.py`): a full-bleed cover (the cover photo, or a linen page with a terracotta panel) with the studio logo, an **At a glance** page (client, address, item and room counts, total, the project note, a contents list with page numbers), the floor plans with the **room boxes and codes drawn on**, the mood board, one section per category with a clean table (photo, code, product with its must-haves and brand · finish · size, room, lead time, qty, unit and total; no price until a shop is chosen; no suppliers, notes or CNY, like the client link), and a one-page summary by room with share bars and the studio's details — USD or CNY, with/without prices, with/without photos; or **by floor** (`?layout=floor`: each floor's plan followed by that floor's rooms with room sub-headers, then whole-house items, then the summary grouped by floor), **purchase order per order** (portrait A4 in the same look: shop, warehouse, products with photo, rooms and codes, boxes, prices, deposit, paid, balance, terms, packing note, signature line; DRAFT on unconfirmed orders) and every item bought from a supplier, the internal **purchase schedule** (shops, CNY or USD, the money by shop), packing list (with where to deliver on a shop's own), box labels (6 per A4), the **loading list** of a shipment, room checklist. Excel export. |
| Client link | Read-only web view of the schedule + PDF download, per project. Includes the interactive plan: the floor plan with the room boxes and item dots, read-only; tapping a room lists what goes in it (photos, quantity, size and finish, USD price once a shop is chosen, delivery status) and the dots show where each item sits. No controls, suppliers, notes or CNY prices are exposed. The one write the link allows: **inspiration pictures** (`POST /c/<token>/inspiration`, a photo or a web link with a caption, for the whole house or one room, `MAX_CLIENT_INSPIRATION` = 12 per room; `…/inspiration/<id>/delete` removes the client's own). |
| Inspiration | Mood-board pictures tagged with a room (`mood_tags`: room, added by the client or not). Each room shows its strip on the plan panel, the Rooms page and its item list, with "Add inspiration" (photo or web link, caption); the client adds theirs through their link, marked "client". Images & plans lists the mood board whole house first, then room by room, and a picture can be moved to another room; the Overview reports pictures from the client; the schedule's mood pages name the room on each picture. A deleted room leaves its pictures as whole-house ones. A picture can be starred as the room's **cover** (`MoodTag.is_cover`, toggled by `POST /p/<id>/images/<image_id>/cover`; `services.room_cover` falls back to the newest picture, the designer's before the client's): a thumbnail on the room's card and a strip when the card is open, a banner at the top of the room panel (designer and client) and a thumbnail in the plan's room list. |
| Import & update | Every upload shows a **preview** first (added, updated, unchanged and skipped rows, new rooms, warnings, each update's changes) and saves nothing until **Apply the import**; the file waits in storage under `imports/p<id>/` between the two steps. **Download the template** (its Rooms sheet is prefilled with the project's rooms and areas; the Shopping List has dropdowns for room, category, unit, status and optional; a How-to sheet), fill it in, upload it. Rooms are matched by code and created when new. The Room cell takes one room, a quick pick (**All rooms**, **All areas**, **All bedrooms**, **All bathrooms**, **All on Ground floor**) or several rooms separated by `;`: one item per room, each with its own code. **Export all items** (= Overview › Documents › Excel export) gives the same file filled in with every item, its **Code** and its cover picture over the Photo cell; **Export a part** (a category, floor, room or status, on the Import page) and the Items page's **Export** of its current filter give the same file with only those items, named after the choice; change it and import it back: a row whose code matches an existing item **updates** it (filled cells change, blank cells stay, `-` clears; code, photos and dots kept; a changed room moves the item), rows without a code are added. Price (CNY), Supplier and Lead time are grey in the sheet: they come from the Buying page, the import never writes them, and the preview warns about rows that try. Pictures come in with the sheet: image files uploaded alongside it, named after the item code or name (`-2` for a second one), or pictures placed over the rows' Photo cells; they go to items that have no photo yet, never twice. The Kinondoni list imports too; rows starting with "(example)" are ignored. |

Single-user: one app password (the designer). Clients and suppliers only ever get share links.

**Help & guide** (`/help`, Studio menu): the user manual in plain words, with screenshots. It opens with the idea in one
minute and a nine-stage walkthrough (studio → project → rooms & areas → plans → items → buying → shipping → the schedule
→ on site), then a section per feature, a table of the documents, what the statuses mean, phone tips and a questions
page; a search box filters it. **Help for this page:** every page has a `?` button in the top bar that opens a drawer with
that page's steps and a link into the guide (the text lives in `app/help_tips.py`); a one-time nudge points at it on a
first visit, empty states link to it, and the supplier and client links get their own version. The screenshots in
`app/static/help/` are generated from a fictional demo project by `tools/help_shots.py` (needs Chromium + Playwright for
Node; see the file). Keep the guide and the tips current when a feature changes.

## Look and feel

Each project has five places, named after the job: **Home** (what needs you next, progress, money, Share & print),
**Design** (Items, Drafts, Rooms, Plan, Images & plans), **Sourcing** (the Buying pages: Products, Quotations, Tracker,
Purchase schedule), **Orders** (Orders, Payments, Suppliers) and **Delivery** (Boxes, Shipments), with tabs inside each and a
small project menu (Share & print, Import & export, Lists, Project settings). Pages keep their text to one sentence under the
title; the steps are in the ? drawer. Project settings → **This project uses** switches floor plans or delivery off for a project that does not need them (nothing is deleted), and Home shows a **Getting started** checklist until the first order is confirmed. Checking a supplier's quotation is three steps (Upload, Review the lines, Check and save); the Payments page is a report with every order's money due. The status "Quoted" is shown as **Shop chosen** (the stored value, the Excel sheet and
the import keep "Quoted").

Mobile-first web app with a clean workspace look: a dark desktop sidebar, a neutral canvas, flat white cards, one
terracotta accent and system sans type; a phone bottom bar with a central Quick capture button. Home opens with four
figures (committed against the budget, paid, still to pay, on site) and the spend by category; Items open as a photo
grid, a card per product; a product's page shows its key figures and a bar per quote to compare the shops at a glance.
Public pages for client and supplier links stay clean and light. All styling is in `app/static/app.css` with system fonts and inline SVG icons, so nothing is
loaded from outside the app.
Every question the app asks before it deletes or resets something (and any notice) is the app's own dialog, a card on
the desktop and a bottom sheet on the phone, never the browser's grey system box.
Every picture (item photos, floor plans and drawing pages, the mood board, receipts) opens in the app's own viewer on top
of the page: fitted to the window, zoom with the buttons, the wheel, a pinch or a double tap, drag to move, ‹ › through
the gallery, and × / Esc / the phone's Back button return to the page as it was. The small copy already on the page shows
at once and the full-size file (the 1600 px photo, the 3200 px plan) replaces it as soon as it has loaded; **Open** gives
the file on its own.

## Stack

FastAPI + Jinja2 (server-rendered, mobile-first, no external CDN — works behind the Great Firewall),
SQLAlchemy on Postgres (Neon) or SQLite for local dev, ReportLab for PDFs, Pillow for photo processing.
Photos are shrunk on the phone (JavaScript) **and** on the server (max 1600 px, JPEG) so uploads work on
factory Wi-Fi. Photo storage: Replit Object Storage, any S3-compatible bucket (Cloudflare R2), or local disk.
On Replit the bucket is the default; a photo saved earlier on the server's own disk is copied into the bucket the
first time it is opened, so it then shows on every computer. Optional: `pypdfium2` (in `requirements.txt`) renders
PDF drawing sets; without it only JPG/PNG plans can be added.

## Run locally

```bash
pip install -r requirements.txt
export APP_PASSWORD=test SECRET_KEY=dev-secret STORAGE_BACKEND=local
uvicorn app.main:app --reload --port 8080
```

Open http://localhost:8080 — SQLite database and photos are created under `./data/`.

## Deploy on Replit (from GitHub)

1. Push this folder to a GitHub repository.
2. Replit → **Create Repl → Import from GitHub** → pick the repo. The `.replit` file already sets the run and
   deployment commands.
3. **Tools → Secrets** — add:
   - `APP_PASSWORD` – the designer's login password
   - `SECRET_KEY` (or `SESSION_SECRET`) – any long random string (signs the session cookie)
   - `DATABASE_URL` – a Neon Postgres connection string (`postgresql://…?sslmode=require`). Create a new
     Neon database for this app; tables are created automatically on first start.
   - `ANTHROPIC_API_KEY` – optional, turns on the Claude auto-fill (Console → API keys); `CLAUDE_MODEL` overrides the model, `CLAUDE_TIMEOUT` the seconds per request (240)
   - `STORAGE_BACKEND` – `replit` (the default on Replit; needs a bucket in **Tools → Object Storage**), or `s3` with
     `S3_BUCKET`, `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` for Cloudflare R2.
     Do **not** use `local` on Replit deployments — the disk is not persistent.
   - optional `APP_NAME` – name shown in the top bar.
   - optional `MAX_IMAGE_PX` (default 1600) and `PLAN_MAX_PX` (default 3200) – largest stored photo / floor-plan size.
4. Press **Run** to test in the workspace, then **Deploy → Autoscale**. You get a `*.replit.app` URL;
   add a custom domain in Deployments if you want.
5. In the app: **Settings** (studio name, phone, email — printed on PDFs and labels) → **New project** →
   **Import** the Excel or add rooms and items by hand.

Pushing new commits to GitHub and re-deploying updates the app. The database and photos are untouched.

## Speed

* Every item photo is stored twice: the full copy (`MAX_IMAGE_PX`, 1600 px) and a **small copy** (`THUMB_PX`, 640 px,
  `ItemPhoto.thumb_key`) that lists, the plan dots, the room panel and the PDF tables use. Photos from before this version
  get theirs from **Studio settings → Speed → Make small versions** (60 per press) and fall back to the full copy meanwhile.
* `/media/<key>` keeps recently served pictures in memory (`MEDIA_CACHE_MB`, default 150) and sends them with a one-year
  `immutable` cache header (keys never change content). PDFs prefetch their pictures in parallel (`storage.prefetch`).
* Pages are gzip-compressed; `app.css` / `app.js` / `plan.js` carry a version stamp (`?v=`) and are cached for a year.
* Relationships load eagerly (`lazy="joined"` for many-to-one, `lazy="selectin"` for collections), so the Overview and the
  Items page run a handful of queries instead of one per item. On Neon that is the difference between seconds and
  a fraction of a second.
* **Starts after a quiet spell are short.** A full start (`main.full_start`: `create_all`, the column migrations, the
  settings row, the plan sheet types and the one-time upgrades) runs only when `main.schema_fingerprint()` changed: a hash
  of every table and column of the models, `COLUMN_MIGRATIONS`, `DATA_MIGRATIONS` and the code of `full_start` itself,
  stored in `schema_marks` as `start:<hash>`. Otherwise a start is one lookup plus `mark_stale`: on Neon that saves about
  a hundred round trips on every Autoscale cold start. A new one-time upgrade goes into `full_start()`, so the fingerprint
  changes with it.
* The projects page reads its four figures per project (items, received, total, boxes) in two grouped queries
  (`services.project_cards`), not a full `summary()` per project (about 15 queries each). The app shell's data
  (`common.nav_context`: the project switcher, the studio, the drafts badge) is read through the page's own session when
  the page has a project, so a request checks out one connection (with `pool_pre_ping`, every checkout is a round trip).
* List and card pictures load as they scroll into view (`loading="lazy" decoding="async"`), so a page's navigation does
  not queue behind a hundred thumbnails on a fresh server; the plan's stage and zoom pictures load at once.
* Every answer carries `Server-Timing: app;dur=<ms>, db;desc="<n> queries"`; a request over `SLOW_MS` (1 s) is printed to
  the deployment log (`slow request: GET /p/3/items 2350 ms, 21 queries`) and listed on **Studio settings → Speed**, which
  also measures the **database round trip** as this server sees it: above about 60 ms the database is far from the app
  (a page runs 15 to 45 queries) and the Neon project belongs in the deployment's region.
* What remains: Replit Autoscale starts the app on the first visit after a quiet spell and Neon wakes its compute;
  an always-on (Reserved VM) deployment and a longer Neon autosuspend remove those seconds.

## Items deleted by mistake

Deleting an item removes it for good (its product, the shops' quotes and the quotation sheets stay; the photo files go
with a product's last line). To bring items back, make an earlier copy of the database and let `tools/restore_items.py`
copy the missing lines back:

1. Neon console → the project → **Branches** → **Create branch**, from a **point in time** just before the delete
   (the free plan keeps only a few hours of history, so do it soon). Copy the branch's connection string.
2. Replit → **Tools → Secrets**: add `RESTORE_URL` = that connection string.
3. Replit **Shell**, in `ffe/`: `python tools/restore_items.py --project Kinondoni --like tile` lists what it would bring
   back; add `--apply` to do it. Lines come back with their ids, rooms, quantities, codes, status, the shop chosen and the
   draft order when that shop's quote still exists (else To buy), dots on the plans, and the photos whose files are still
   there (else the quotation line's or the shop's picture). Nothing else changes.
4. Delete the Neon branch and the `RESTORE_URL` secret afterwards.

Without an earlier copy, add the lines again (the item form, or an import sheet: Import & export). A product whose lines
were all deleted keeps its quotes and quotation lines, and new lines with the same name, size and finish rejoin it, so
the shops' prices come back with them.

## Notes for use in China

* No Google services are used anywhere (fonts, maps, auth, storage). Everything is served by the app.
* Share links (`/s/<token>` for suppliers, `/c/<token>` for clients) can be sent on WeChat; they open in
  the WeChat browser.
* If `*.replit.app` is unreachable from a particular network, a custom domain behind Cloudflare usually is.

## Layout

```
app/main.py           app start, login, settings, media
app/models.py         tables: projects, project_images (mood board + plans), plan_tags, room_pins, item_pins, drawing_sets,
                      drawing_pages (title block per PDF page), rooms (kind: room | area), items, item_prices (what was
                      typed when a price was in USD), item_photos, suppliers, supplier_links, payments, cartons, settings,
                      floors (the project's floor list), mood_tags (room inspiration), plan_layers (what a plan can show),
                      products (buying data of a product: allowance, pack), quotes (a shop's offer), purchases (bought
                      for whole rooms: items.purchase_id), orders (one shop's purchases, numbered: purchases.order_id,
                      payments.order_id), shipments (a container: cartons.shipment_id; cartons.warehouse_on),
                      project_lists (the project's categories, units, payment types and containers, one table)
app/routers/          projects, rooms, items, buy (Buying pages + Tracker + the internal schedule PDF), orders, suppliers, payments,
                      cartons (Shipping › Boxes), shipping (Shipments), share (public links), exports, importer,
                      capture (quick capture + drafts), clip (Save from web bookmarklet + /clip page),
                      plan (interactive plan: /p/<id>/plan, room panel fragment, room box and item dot save/delete;
                      share.py renders the same plan read-only on /c/<token> through plan.py's helpers)
app/storage.py        photos: replit | s3 | local backends, shrink on save, disk-to-bucket copy on first read
app/drawings.py       floor plans: PDF page rendering (pypdfium2, optional) and floor matching between plans and rooms
app/buying.py         products, quotes, purchases: quantities to order, stages, buying for whole rooms, the one-time upgrade;
                      Ledger (purchase views, order totals and payments once per request), settle (statuses follow orders)
app/ordering.py       orders: refs, deposit from terms, new / add / take off / confirm / delete, payments, OrderView, the
                      WeChat message, the tracker's figures and its needs-attention list
app/shipping.py       boxes and shipments: the room lines a box holds (item codes), where a box is, stages, capacity and what
                      boxes fit, shipment actions, settle (Shipped / Received follow the boxes), the tracker's shipping lines
app/lists.py          the project's own lists and defaults: reading (categories(), units(), whole_units(), containers(),
                      ship_modes(), deposit_pct()…), seeding new projects, rename / reorder / delete-with-move, the one-time upgrade
app/layers.py         plan sheet types (what a plan shows: plan_layers, edited under Studio settings), cached; title-block words; kinds
app/refs.py           reference sheets: references on a PDF page with positions (pypdfium2), the ink-block crop of a drawing,
                      match refs to items, attach / drop the cut-out drawing as the item's picture
app/webimage.py       fetch a picture (+ page text) from a web link (direct image or a page's og:image / largest <img>)
app/ai.py             Claude auto-fill: suggest_item() from page text + picture, apply_suggestion() onto an Item
app/pdf/              schedule.py (client FF&E PDF), order.py (purchase order of an order), packing.py (packing list, labels,
                      all items of a supplier, room checklist), purchase.py (internal purchase schedule), shipping.py
                      (loading list of a shipment)
app/templates/        Jinja2 pages        app/static/        app.css, app.js, plan.js (Plan page and the client plan)
```

## Schema changes

Tables are created with `create_all` on startup. Columns added to tables that already exist are listed in
`app/db.py` → `COLUMN_MIGRATIONS` with the SQL that adds them, and `migrate()` applies the missing ones at every
startup (SQLite and Postgres). So a new column needs two edits, `models.py` and that list, and nothing by hand on
Neon. New tables need nothing beyond `models.py`.

Columns added after the first deployment (all applied automatically now):

```sql
ALTER TABLE items ADD COLUMN draft BOOLEAN NOT NULL DEFAULT FALSE;     -- quick capture drafts
ALTER TABLE rooms ADD COLUMN kind  VARCHAR(10) NOT NULL DEFAULT 'room';  -- room | area
ALTER TABLE items ADD COLUMN purchase_id INTEGER;                      -- the purchase supplying the line (Buying)
ALTER TABLE projects ADD COLUMN orders_made INTEGER NOT NULL DEFAULT 0; -- the last order number given (never reused)
ALTER TABLE purchases ADD COLUMN order_id INTEGER;                     -- the order a purchase is on
ALTER TABLE payments ADD COLUMN order_id INTEGER;                      -- the order a payment pays
ALTER TABLE settings ADD COLUMN warehouse_name VARCHAR(160) NOT NULL DEFAULT '';   -- the consolidation warehouse
ALTER TABLE settings ADD COLUMN warehouse_address TEXT NOT NULL DEFAULT '';
ALTER TABLE settings ADD COLUMN warehouse_contact VARCHAR(160) NOT NULL DEFAULT '';
ALTER TABLE projects ADD COLUMN shipments_made INTEGER NOT NULL DEFAULT 0; -- the last shipment number given (never reused)
ALTER TABLE cartons ADD COLUMN warehouse_on DATE;                      -- the day the box reached the warehouse
ALTER TABLE cartons ADD COLUMN shipment_id INTEGER;                    -- the shipment the box is on
ALTER TABLE projects ADD COLUMN deposit_pct FLOAT NOT NULL DEFAULT 30;  -- the project's defaults (Lists page)
ALTER TABLE projects ADD COLUMN soon_days INTEGER NOT NULL DEFAULT 7;
ALTER TABLE projects ADD COLUMN balance_days INTEGER NOT NULL DEFAULT 14;
ALTER TABLE projects ADD COLUMN lcl_up_to FLOAT NOT NULL DEFAULT 12;
-- New tables, created automatically: plan_tags, drawing_sets, drawing_pages, room_pins, item_pins, item_prices,
-- products, quotes, purchases, orders, shipments, project_lists (filled once for existing projects: lists.upgrade).
```

After upgrading to the rooms-and-areas version, open each project's Rooms page once and press **Sort rooms & areas by
name** (or set the Kind by hand): every existing entry starts as a room.

## Buying, prices and currency

- An item is the generic requirement (what, where, how many, the preferred brand). The room lines of one **product**
  point to it (`Item.product_id`); the product keeps the details that are one for all its rooms (name, size, finish, spec,
  brand, category, unit) and lines that read the same (`services.content_key`: name + size + finish) are linked to the same
  product by `buying.sync_products`; `buying.py` holds its buying data: `Product`
  (allowance, pack size and name, notes), `Quote` (one shop's offer) and `Purchase` (what is bought from one shop; the
  room lines it supplies point to it with `items.purchase_id`). A line is always bought whole from one shop.
- `Item.unit_price` stays CNY and is written **only by a purchase** (`buying.cover`): the line takes the purchase's
  supplier, unit price, lead time and USD entry, and moves To buy → Quoted; `buying.uncover` clears them (Quoted → To
  buy). Totals, PDFs, Excel, share links, payments and the supplier pages read the line as before. The item form, the
  Drafts form and the import never set a supplier, price or lead time.
- A quote's price is typed in **CNY or USD**; a USD amount is converted at `project.rate` and the typed amount kept
  (`Quote.currency` / `amount`); the lines bought from it carry it in `item_prices`. Correcting a quote updates its
  purchase and lines (`buying.follow_quote`); deleting a quote keeps the purchase (its own copy of shop, brand, price).
- **What to order** = the rooms' quantity × (1 + allowance), rounded up to whole packs when the pack size is known,
  else to whole pieces for pcs/set/box/roll (`buying.order_qty`); a purchase can carry a quantity set by hand.
  Committed = what to order × the shop's price, per purchase.
- Renames keep the buying data: a product's identity is its id, so a product renamed in every room keeps its quotes and
  purchases; a line renamed alone leaves for the product that reads like it and loses its old product's shop; two products
  that come to read the same merge (`buying.sync_products`, which `follow_renames` calls). Purchases without lines are pruned.
  Existing projects were linked once at start (`buying.link_products`).
- The client schedule and link show no price for a line until a shop is chosen for it.
- **Orders** (`ordering.py`): `Order` = purchases of one shop (`purchases.order_id`), numbered per project
  (`Project.orders_made` keeps the last number so a deleted order's number is never given again), a draft until
  `confirmed_on` is set; `confirmed_total` keeps the total it was confirmed at. Its total is worked out from its
  purchases (`buying.Ledger`: allowance and whole packs included), its payments are `payments.order_id`. Every change to
  purchases, orders or payments ends with `buying.settle`: on lines that are on a confirmed order, To buy / Quoted /
  Ordered / Paid follow it (Ordered, Paid once paid in full); a draft only lifts To buy to Quoted; Shipped and Received,
  and lines on no order, are left alone. Taking a purchase off a confirmed order or
  Back to a draft sets its lines back to Quoted. Deleting an order (`ordering.delete`) removes its purchases, so their
  rooms are To buy again and the saved quotation (Order everything from this sheet) or a new one orders them again; a
  purchase with a room Shipped or Received stays, off any order. `POST /p/<id>/orders/release` (`ordering.release`)
  clears loose purchases under Ready to order the same way. Order purchases and payments are read through the Ledger (from the
  room lines and `p.payments`), never order by order.
- Supplier money: **on orders** = the confirmed orders' totals, **paid** = every payment to the supplier on the project,
  **to pay** = on orders − paid (`services.summary`, `ordering.tracker`).
- One-time upgrade at the first start of this version (`buying.upgrade`, guarded by the `buying.v1` schema mark):
  lines of the supplier named "Test" and prices without a supplier are cleared; every other supplier typed on a line
  becomes a quote and a purchase covering those lines (statuses kept); a draft's price moves into its notes.

Every price on the designer's pages shows its USD. With amounts shown in CNY the dollars follow each figure in
small grey type (`.usd`, from the `cur` / `cur_num` filters, `cur_range`, and `usd` after a quotation's own CNY
amounts); big figures keep one currency with the other on the line under them. Messages and hover titles read
"¥8,762 ($1,234)". The shop's purchase order and WeChat text stay in CNY.

## Fit the budget

**Sourcing → Budget** (`/p/<id>/buying/budget`, `app/budget.py`, `templates/buying/budget.html`) brings the total back
within the project's budget from one page. "Now" is the Tracker's estimate: purchases as the orders count them, plus the
estimate quote for rooms with no shop. **Where to cut** lists the savings, biggest first: a cheaper shop that already
quoted, lines marked optional, quantities typed by hand above the rooms' need; **Try it** sets the change on the page.
Every product, the dearest first, opens to change a room's quantity, drop a room, or buy its open rooms from another
shop; each product shows quantity to order × unit price = amount per shop, each room its amount, and the list ends with
the **Total** (By category above it splits the total and filters the list; Sort by dearest, name, category or changed;
**Excel** = `GET /p/<id>/buying/budget.xlsx`, `budget.workbook`; products flagged Find cheaper with a budget price show their amount at it, `at_budget` / `budget_saves`, and **At your budget prices** under the Total gives the total if all were bought at those prices, unlocked rooms only; the Excel adds the budget price and the amount at it). The page's script recomputes the totals as you go and nothing is saved until **Apply changes** (`POST` the same
URL: `qty_<line>`, `drop_<line>`, `switch_<product>`, `reset_<purchase>`, `restore_<line>`). A dropped room gets the
status **Not buying** (`config.NOT_BUYING`): it leaves its purchase and order, and `buying.groups` leaves it out of
buying, the Tracker and every estimate; ticking it under Not buying brings it back as To buy. Paid, shipped and received
lines are locked.

## Supplier quotations

- Tests: `python tests/test_flow.py` runs the whole walk (prints ALL OK); `python tests/test_flow.py quotations` runs
  the setup, the sections the named one depends on, and that section; `--list` shows the sections and last times.
- **Buying › Quotations** (`app/quotations.py`, `routers/quotations.py`): a supplier's own Excel quotation (.xlsx with its
  pictures, .xls through `xlrd` without them) is read whatever its layout: the header block (date, valid until, sales,
  lead time, payment terms), the header row found by its words (`HEADER_WORDS`, merged headers filled to the right,
  several tables on one sheet), the lines with section headings, item numbers, sizes (or width × height), packs, weights,
  pictures by row anchor, the extra charges, the total, an after-discount total and the terms. The file, its pictures and
  the preview's state wait in storage under `quotations/p<id>/` between the preview and apply, like the Excel import.
- The page (`buying/quotations.html`): **Waiting for you** (the `QuotationUpload` rows not posted: drafts, ready to check,
  reading, waiting for Claude, failed, stuck) first, then the upload form with a drop zone (`.qx-drop`: the file input
  fills the dashed area, a dropped file is put on it) beside the inquiry sheet form, then **Received**: a card per shop
  (`.qx-shopcard`) with its sheets as rows linking to the document page. The empty state shows only with nothing waiting.
- The check (`buying/quotation_preview.html`), step 2: a count of the lines decided with a bar (`#qi-n-done`), the tabs
  To check / All / Skipped (`.qi-filter` chips `data-f` open | all | skip; Not sure, New and Parts under **More tools**
  with Next to check, Skip the lines without a product and the legend), the Split by model cards above the lines, and
  each line as *on the shop's sheet → in your design* with Yes / Change… / Not this…. A line's `details.qi-more` opens
  as a side panel (a bottom sheet on the phone; `body.qi-drawer` draws the backdrop; one open at a time; Esc, × or a tap
  beside it closes it); it no longer opens by itself on load. Step 3 adds the sheet's total against its lines
  (`#sim-total`) and **Prices** (`#sim-prices`, `prices()` in the page script: per product the price per unit after the
  discount against this shop's earlier quote and the cheapest other shop, from the product option's `data-q`). On the
  phone the header shrinks to the title and the steps.
- The saved quotation page (`buying/quotation.html`): **Choose per room** (`#choices`, shown whenever
  `multi_line_products(q)` has a product): a grid of the product's rooms (`quotations.choice_rooms(p, m)`: chosen line ids,
  bought at the average, from another quote, locked) against the sheet's lines, one form for every product, posting `product` per
  product, `pick_<product>_<room id>` = line ids and `touched` (the products whose ticks changed; the page script adds
  them and refuses to post with none) to `POST /quotations/<q>/choose` → `quotations.choose_lines()` per touched product (the lines made options first through `set_options`, then
  `buying.choose_options` with the option quotes; a room with nothing of this sheet ticked keeps another sheet's option)
  + `_placed` (the shop's draft order) + `settle`. **Adjust this quotation** (`#advanced`) holds What it comes to now
  (`#now`: the products whose amount at today's design differs from the sheet first, biggest first, with a +/− pill and a
  Show only the ones that differ box; Use the sheet's quantity per product or for all, quantities up or down, rooms on a
  confirmed order included and Shipped / Received ones locked) and Products and variants (`#variants`) as tabs; Not quoted (`#gaps`) is a folded `details`. The choose and
  options routes redirect with `at=choices`, and the page then shows the result inside the card (where `#choices` lands)
  instead of at the top. The options buttons post `opt=<product>:<0|1>` (the old `product` + `on` still work). The cells'
  checkboxes cover the whole cell (a hidden input with `pointer-events:none` missed taps on iPhone Safari). (`.qa-tab` / `.qa-panel`; `#now` or `#variants` in the address
  opens that tab; without JavaScript both show).
- **What's next** on a saved quotation (`#next`): `quotations.order_plan(p, q, gs)` (per product the sheet quotes on one
  line, or lines kept as one quote: the rooms with no shop, the rooms already bought from it, those bought elsewhere;
  products on two lines or more are left to Choose per room) feeds **Order everything from this sheet** →
  `POST /quotations/<q>/order-all` → `quotations.order_all()` (`buying.buy` per product; the Put on choice defaults to
  `quotations.sheet_draft`, the shop's draft already holding this sheet's products, so one sheet makes one order) + `_placed` (the shop's draft
  order) + `settle`. The strip also lists the rooms to choose, the shop's draft orders, the lines whose difference was
  "asked the shop" as a message to copy, an expired sheet, the products not quoted and the next upload waiting. The
  Quotations page shows a status per sheet (`quotations.sheet_status`: rooms to order, rooms to choose, order to confirm,
  ordered). `gs` = the product groups built once per request (`group_of` rebuilds them per call). The header keeps
  Compare shops and puts the original file, the shop, Upload a revised sheet and the terms under **More**; a line's notes
  fold behind a count pill.
- The check, round 3: sure matches (`sureOnes()`) are accepted on load unless the preview is a draft (`#qi-auto` says how
  many); a red difference note carries its decision buttons (`.qi-decs`, setting the `dec_<product>_<slug>` select of the
  now folded `details#qi-diffs`); the split card shows only when the prices or the shop's codes differ; By product moved to
  step 3 (`#qi-byprod` in `#qi-byprod-wrap`); step 3 opens on `#sim-sum` (one line) and `#sim-warn` (open decisions, the
  total, dearer prices, short or over quantities) with the tiles and tables folded (`details.qi-s3more`); the document card
  shows the shop and dates and folds the rest (`details.qi-docmore`).
- Matching ranks the shortlist on the uncapped score (`score(line, c, raw=True)`): two products may both reach
  `MAX_SCORE` on words and size, and the one whose whole name the line carries must come first; `hall` (corridor, lobby)
  is a qualifier like kitchen, so a product named for a place the line does not name loses ground.
- The upload (`quotations.start_upload`) keeps the file, makes a `quotation_uploads` row and reads the sheet on a thread
  (`process_upload`: stages saved → reading → pictures → matching → done, or error); the form posts with
  `Accept: application/json` to show the bytes going up, `/quotations/working/<id>` shows the stages (polling
  `/working/<id>/status`) and opens the preview when done. When Claude is wanted and cannot be reached (the request is
  tried three times, `RETRY_WAITS`), the upload stops at stage `waiting` with the sheet and pictures kept instead of
  silently matching by words: the page offers **Try Claude again** and **Continue without Claude**
  (`POST /working/<id>/retry`, `claude=1|0`, `quotations.retry_matching` → `match_upload` on a thread); the Quotations
  page lists it as "Waiting for Claude".
- `POST /quotations/currency` (`set_currency` = CNY | USD, the whole preview form posted with it) answers the "no currency on the
  sheet" warning: the state's currency is set, the warning dropped and the choices kept under a new key (not as a draft).
- `POST /quotations/draft` keeps the preview's choices and document fields in the state (a new key each time, the
  upload row pointing at it, `message = "draft"`); the preview reads them back over the suggestions; the Quotations
  page lists the uploads not yet posted (drafts, ready, reading, failed) with Continue and Discard
  (`/working/<id>/discard`). Apply and cancel delete the upload row.
- Matching: a confirmed match from an earlier sheet of the same shop (`quote_matches`, by item number or wording), the
  same wording confirmed on any shop's sheet (`quote_matches` rows with no supplier) or our own code (a reply to the
  inquiry sheet) wins; otherwise `score()` shortlists products by words, size, unit, rooms and
  quantity, and Claude (`ai._call` with `SUGGEST_SYSTEM` / `SUGGEST_SCHEMA`, effort medium, up to 40 line pictures) picks
  from the shortlists with a confidence and a reason when `ANTHROPIC_API_KEY` is set. The designer confirms every line on
  the preview: quote (with the product, found through the chips or the line's search box: words, a room code or our
  item code; an "Also for …" chip puts the product on the lines with the same item number and unit), new (an item is
  created in the rooms ticked on a checklist with the quick picks plus "Rooms with a basin" = `related_rooms`, the rooms of
  the products sharing a word with the line; Claude may name the room codes), merge (into another line), extra, skip. Lines
  not surely matched carry `options()` (the likeliest product, a new item in the rooms that fit, a line it may be part of)
  as one-press chips; the page writes "When you save" under each line and a "Before you save" checklist. Countable units
  (pcs, set, each…) compare as one (`_same_unit`). A word match under 0.45 is not pre-selected (the chips stay); green
  starts at `SURE` = 0.8, above what words alone reach (`MAX_SCORE` 0.75). The page: counts with Show filters and Next to
  check, the lines, the simulation, The document folded (`<details id="document">`), the save bar with "n to decide"; one
  product list in `<template id="qi-prod-tpl">` cloned into a line's select when it is opened (`fill()`), so a 30-line
  preview is ~300 KB instead of 1.3 MB; the size / unit / quantity flags are recomputed in the page when the pick changes.
  Saving without a shop keeps the choices (`_stash`, shared with `/quotations/draft`, which also makes the upload row when it
  is gone) and reopens the preview on The document. `_preview_ctx` warns when the lines do not add up to the total less the
  charges. Memory by item number (`shortlist`): trusted alone only when the number means one product or the wording agrees,
  else the products it meant are offered at 0.6. `apply` spreads the discount over the lines (the charges inside the total are
  not discounted); `delete` keeps a quote a purchase uses or another quotation's line points at. `Quotation.expires` /
  `.expired` (`quotations.expiry`: a date, or "N days / weeks / months" from the quote date) show "expired" on the list, the
  document page and the product page. Servant / staff quarters lines are skipped by
  default.
- Apply (`quotations.apply`): a `Quotation` row (supplier, title, date, validity, currency, total, discount, charges,
  terms, lead time, the file) with a `QuotationLine` per line (as written, picture, action, product, quote, merged-into),
  one `Quote` per product (a shop that already quoted the product has that quote corrected through `buying.follow_quote`,
  never a second one; lines of the same product combined: total amount over total quantity, merged lines' amounts
  added, the discount pro rata, the item numbers in `Quote.model`, the picture copied, the lead time from the sheet, the
  differences noted), new items with `next_code`, and the matches remembered. Deleting a quotation deletes the quotes it
  made that no purchase uses.
- Amending a saved quotation: every line has Change… (`/quotations/<q>/lines/<line>`): re-match it (another product, a new item,
  part of another line, an extra charge, skip), correct its quantity / unit / price, or let it also price other products
  (`QuotationLineAlso`, table `quotation_line_also`); the Not quoted card offers the same from the product's side (`/assign`,
  Also price / Move here). This sheet's quotes on the products touched are made again from the lines now on them
  (`quotations.reprice`, the same pricing as saving); a quote left without lines goes unless bought from, a quote bought from
  takes the new price, both said on the page. A sheet revised by a later one is amended there.
- The shop of a quotation: every shop dropdown that makes quotes (upload form, preview, a product's Add a quote) has a search
  box (`select[data-find]` in app.js): typing narrows the list, one match is chosen, a name no shop has becomes "+ New shop…"
  with that name. A sheet uploaded without a shop is matched to one of ours when it is clear (`quotations.guess_supplier`:
  item numbers confirmed for that shop, its sales person as the shop's contact, a distinctive word of its name in the file
  name or header) before the lines are matched, so the shop's remembered matches apply; the preview says which and why.
- What differs from your design (`quotations.differences`, `decided`, `accept_into_items`): the spec clashes between a line and
  its product (thickness, slip rating, finish, material: kind, offered, asked, the question for the shop, `slug`,
  `can_update`) are grouped on the preview (`_diff_groups`: one group per difference, a row per product) with a decision per
  product and difference, `dec_<product>_<slug>` = quote (accepted for this quotation) | items (accepted, and the product's
  room lines take the offer: name / size / finish / spec rewritten by `_swap`, a note on each line, then
  `buying.follow_renames`) | ask (into the page's "Message to the shop" for WeChat) | "" (left open). The decision is written
  after the flag on the `QuotationLine` and the `Quote` notes ("(accepted for this quotation)", "(accepted: the design now
  says matt)", "(asked the shop)"; green on the document page), a draft keeps them (`state["decisions"]`), and the save
  message counts the products changed. "Yes to every Sure line" confirms the green lines in one press.
- Variants (`quotations.split_products`, `families`, `set_variants`): on the preview, lines with different models or
  prices on one product get a "Split … by model" card (`split_<product>`, `vlabel_<line>`, `vrooms_<line>`; the rooms
  pre-ticked from `room_hints`, which reads the line's place first — a Remarks cell "For <room>" is the place when the
  sheet has no place column); `apply` then gives each line's rooms the line's variant as their size before matching
  (`variant_label`: "2.5 HP" from the words, else the item number), so every model becomes a product with its rooms and
  quote (`buying.follow_renames`); the generic product left without rooms, quotes or purchases is removed. The document
  page's "Products and variants" card (`POST /quotations/<q>/variants`: `label_<product>`, `var_<item>`) renames
  variants and moves room lines between them; the preview's quantities table groups a family's variants under one row.
- Options on a saved sheet (`quotations.multi_line_products`, `set_options`): the quotation page's `#choices` card lists the
  products two or more lines quote; `POST /quotations/<q>/options` (`product`, `on` = 1 | 0, `label_<line>`) makes them a
  quote per line with `option_label` (the combined quote deleted) or back into one quote, then `reprice`; refused while a
  quote that would go has purchases.
- What a saved sheet comes to now (`quotations.now_rows`, `now_amount`, `now_chips`, `tried_quantities`, `revised_lines`,
  `revised_workbook`, `apply_now`): the quotation page's `#now` card compares the sheet's amount with the shop's unit prices ×
  today's design quantities (allowance and packs as Buying) and lets the page's script try leaving rooms out (`keep_<item>`)
  or lowering quantities (`qty_<item>`). `POST /quotations/<q>/now` writes them into the design (0 = the line is deleted,
  photos released; lines on a confirmed order are skipped) and `POST /quotations/<q>/revised.xlsx` returns the shop's lines
  with the new quantities (by the rooms a line's place names, else in proportion to the product's quantity to order).
- Options to choose (`Quote.option_label`, `quotations.option_labels`, `buying.choose_options`): the split card's third
  choice (`split_<product>` = `opts`; `1` = split by model, '' = keep as one) saves each line of the product as its own
  quote named by `vlabel_<line>` (else `variant_label`, else Option A, B…; `existing_quote(product, shop, option)` finds it
  on the next sheet; `reprice` reprices an option from its line alone and drops an option whose line moved away). The
  product page's `#options` grid (`POST /p/<id>/buying/<product>/options`: `pick_<room id>` = option quote ids, or `all`)
  buys each room from the options ticked; a second option adds a line in the room with the same quantity, dropping it
  deletes that line, rooms on a confirmed order are kept. `Group.estimate_quote` (the dearest option while options are
  open) is what the Tracker estimates with; a line bought from an option shows the option's supplier picture (`Item.option_cover`
  first in `Item.cover`); `Group.rooms_open` drives the Tracker's attention line and `/buying?options=1`.
- A sheet with a summary table and its breakdown: `_parse_sheet` numbers the tables (`line["table"]`) and `_mark_breakdowns`
  sets `summary_of` / `part_of` when one table's lines add up to a line of another; `suggest` merges the parts into the
  summary line and `apply` / the preview count their amounts once (`is_breakdown`). `Quotation.replaces_id` (column via
  `COLUMN_MIGRATIONS`) is set by `apply` when the sheet corrected an earlier document's quotes; the list marks the revision
  and folds the earlier one under "Earlier revisions", the document pages link both ways, "Upload a revised sheet" opens
  `/quotations?supplier=<id>` with the shop pre-selected.
- `GET /p/<id>/quotations/compare?category=&currency=` (`quotations.compare`): the category's products against the shops
  that priced them (the latest priced quote per shop, CNY per unit shown in USD or CNY), the lowest marked, who is bought
  from, and a Buy form per cell posting to the existing `/buying/<product>/quotes/<q>/buy` with `next` back to the grid.
  Uploads: `quotations.mark_stale()` at startup marks rows still at a working stage as failed (the thread died with the old
  server); the Quotations page shows "Stuck" and allows Discard on a working row silent for 10 minutes; `match_upload`
  turns any other exception into an error row. An .xls upload warns on the preview that its pictures could not be read.
  The preview has "Skip the lines without a product" and "Skip this section" buttons.
- `GET /p/<id>/quotations/inquiry.xlsx?category=&floor=&currency=` is the inquiry sheet for a supplier: one row per
  product with our code, photo, spec, rooms, quantity and yellow cells for their price; a reply keeps the code column and
  matches on import. New tables: `quotations`, `quotation_lines`, `quote_matches`, `quotation_uploads` (create_all). New dependency: `xlrd`.

## Shipping

- A box (`cartons`) names the room lines it holds in `item_codes`: the codes ticked on the box form, then any free text
  ("x2", a code not in the list). `shipping.Boxes(p)` reads them against the project's live codes once per request
  (`lines_of`: box → lines, `boxes_of`: line → boxes); `split_codes` / `join_codes` move between the ticks and the text.
- Where a box is: received → on site; `shipment_id` → on a shipment; `warehouse_on` → at the warehouse; else at the shop.
- A shipment (`shipments`) is numbered per project (`projects.shipments_made` keeps the last number). Its stage comes from
  its dates: Delivered (`delivered_on`), Arrived (`arrived_on`), At sea (loaded and the ETD passed), Loaded (`loaded_on`),
  else Planning. Receiving every box of a shipment sets its arrival and delivery dates when they are missing.
- `shipping.settle(db, p, undone)` ends every change to boxes or shipments: a line whose boxes are all loaded (or
  received) becomes Shipped, all received Received; a status is raised only from To buy / Quoted / Ordered / Paid
  (Received from anything). The lines named by boxes whose step was undone (taken off, loading undone, not received,
  edited, deleted, shipment deleted) step back to what their order gives them (Ordered or Paid; Paid when bought outside
  an order, To buy without a shop). A line no box names is never touched.
- Space: the project's containers (Lists page: CBM a container takes in practice, payload kg) and its LCL point (12 CBM
  to start with); `shipping.fits(p, cbm, kg)` names what a volume needs.
- Where to deliver (packing link, the shop's packing list): `shipping.deliver_to` = the shop's latest order's Deliver to
  (confirmed first), else Studio settings → Warehouse, else the project's address.

## Floor plans and drawing sets

- **Images & plans** (`/p/<id>/images`): "Add floor plans" takes JPG/PNG (added at once, tagged with the floor you picked
  from the project's floor list and the sheet ref you typed) or a PDF drawing set (up to `MAX_PDF_MB` = 40 MB, `MAX_PDF_PAGES` = 60 pages). A PDF opens the
  page picker (`/p/<id>/images/sets/<set>`): tick the plan pages, give each a floor and sheet ref, up to
  `PICK_MAX_PAGES` = 12 per go. The PDF stays listed under "Drawing sets" (download, pick more pages, delete; pages
  already added stay).
- The title block of every PDF page is read at upload (`drawings.page_text` + `drawings.read_title_block`, stored in
  `drawing_pages`): the drawing title (e.g. "Ground Floor Plan (Furniture Layout)"), the sheet number (A-102, after a
  "Drawing No" label when there is one, else the last sheet-like token on the page) and the floor it names. Pages whose
  title says floor / roof / site plan are pre-ticked; elevations, sections, services drawings, notes that merely refer to
  a plan, and cover sheets listing several plans are not. The floor comes only from the detected title; the sheet number
  is taken after a "Drawing No" label (same line or the values row below it), else the last plausible sheet-like token
  on the page, never addresses, revisions or marks (REV, BOX, ISO, DN, D-, W-, P-). The caption is prefilled with the
  title minus the floor and the word "plan" ("Furniture Layout"). Suggestions only: nothing is added until "Add ticked
  pages".
- Every plan is stored twice: a 1600 px preview (pages, galleries) and a full-size copy at `PLAN_MAX_PX` (default
  3200 px, env `PLAN_MAX_PX`) used in PDFs and by "open full size". Phone uploads of plans are compressed to the same size.
- A plan's floor is matched to `Room.floor` ignoring case and a trailing "floor"/"level" ("ground floor" = "Ground").
  Floors like "All", "Outside" or "Whole house" are not floors: their rooms and plans go under "Whole house / other".
  Untagged plans (older uploads, `/clip`) still print up front in the schedule.
- Where plans show: Rooms page (grouped by floor, plan strip per floor, "Plan" button per room), client link
  (`/c/<token>`, with a "PDF by floor" button), room checklist PDF (page 1), client schedule (floor plan overview in
  the category layout; each floor's plan before its rooms in the by-floor layout). Labels, packing lists, POs and
  supplier pages stay as they are.
- PDF page rendering needs `pypdfium2` (a pip wheel; no system packages). Without it the page says so and plan
  images still work.

## Interactive plan

- **Plan** (`/p/<id>/plan`) is in the project navigation (sidebar, phone tab bar, More sheet) and linked from the
  Overview ("Plan view", and every room in "By room"), the Rooms page ("Open the plan", "On the plan" / "Place on
  plan" per room), Images & plans ("n rooms marked · mark rooms" under each plan) and the item list filtered by a
  room ("On the plan"). `?plan=<image id>` picks the plan, `?room=<room id>` opens that room (without `plan`, the
  plan the room is marked on, else its floor's plan), `?mode=mark` marks rooms.
- A room's box is a `RoomPin` (table `room_pins`: plan image, room, x/y/w/h as fractions 0..1 of the image, one per
  room per plan; deleted with the plan or the room). Boxes drawn backwards are normalised and clipped to the image;
  boxes under 1% of the image are refused. `POST /p/<id>/plan/pins` (form: image_id, room_id, x, y, w, h) saves or
  replaces, `POST /p/<id>/plan/pins/<pin>/delete` removes; both answer JSON when asked with `Accept: application/json`
  and redirect otherwise.
- The room panel is `GET /p/<id>/plan/room/<room>?plan=<image>`: an HTML fragment that `plan.js` fetches when a box
  is tapped. The same fragment renders inline for `?room=`, so deep links and browsers without JavaScript still work.
  Item links carry `next=` back to the plan; the item form and the room form honour `next` (same-site paths only).
- Rooms are matched to a plan by floor like everywhere else (`Room.floor` vs the plan's floor tag). A plan with no
  real floor offers the whole-house rooms; any other room can still be placed from "Rooms on other floors".
- **Zoomed room.** `drawings.room_zoom(p, room, items)` gives the room's plan, box, a crop rectangle (`crop_rect`: the box
  plus a 25 % margin, at least 22 % of the image, kept inside it) and the room's dots labelled with the number part of
  their codes. `plan/_zoom.html` renders it as a card (the preview image cropped by CSS/JS in `app.js` `fitZoom`; tap a
  dot → `#item-<id>` highlighted; tap the card → the plan) on the item list filtered by a room and on the Rooms page.
  `drawings.render_room_crop` cuts the full-size plan with Pillow, draws the outline and the numbered dots, and is page
  one of the room checklist PDF (`ON THE PLAN`); rooms without a box keep the whole floor plan there.
- **Item dots.** An item's spot on a plan is an `ItemPin` (table `item_pins`: plan image, item, x/y as fractions of the
  image, one per item per plan; deleted with the plan or the item; drafts cannot be placed). In the room panel, the pin
  button on an item starts placing: the next tap on the plan saves the dot (`POST /p/<id>/plan/item-pins`, form:
  image_id, item_id, x, y; saving again moves it), drag a dot to move it, × on the row (tapped twice) removes it
  (`POST /p/<id>/plan/item-pins/<pin>/delete`). Tapping a dot opens its room with the item highlighted; `?item=<id>`
  deep-links the same (alone, it opens the item's room). Dots show the cover photo or the category's first letter,
  ringed in the status colour, with code, name and status on hover. The "Items" button in the tools hides or shows the
  dots (remembered on the device); mark mode hides them. The item form has an "On the plan" / "Plan" button. A dot
  belongs to a room's box: moving the item to another room, or deleting the room, removes the item's dots so it can be
  placed again from its new room's panel.
- **Client link.** `/c/<token>` embeds the same plan read-only (tabs, boxes, dots, zoom), between the mood board and the
  schedule; `?plan=` / `?room=` deep-link a room, `?item=` highlights an item (alone, it opens the item's room), and
  `GET /c/<token>/plan/room/<room>` serves the panel fragment. Plan, room and item ids from another project are ignored. The read-only panel shows photo, quantity, brand, size, finish, USD line total and the status badge; no
  status controls, suppliers, notes, CNY prices, room form or designer links. Everything stays scoped to the token.
- The page uses the 1600 px preview and swaps in the full-size copy once zoomed to 2× or more.
