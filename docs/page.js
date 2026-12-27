const $ = (id) => document.getElementById(id);
const whole = (n) => Math.round(n).toLocaleString("en-US");
const money = (n) => `${whole(n)} SAR`;
const percent = (n) => `${n.toFixed(1)}%`;
const day = (iso, options = { day: "numeric", month: "short" }) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", { ...options, timeZone: "UTC" });

function table(id, head, rows) {
  const cells = (tag, row) => row.map((cell) => `<${tag}>${cell}</${tag}>`).join("");
  $(id).innerHTML = `<table><thead><tr>${cells("th", head)}</tr></thead><tbody>${
    rows.map((row) => `<tr>${cells("td", row)}</tr>`).join("")}</tbody></table>`;
}

const svg = (width, height, label, body) =>
  `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${label}">${body}</svg>`;
// A bar with rounded corners on its data end only.
const column = (x, y, w, h, fill, tip, extra = "") => {
  const r = Math.min(4, h);
  return `<path d="M${x},${y + h}V${y + r}q0,${-r} ${r},${-r}H${x + w - r}q${r},0 ${r},${r}V${y + h}Z" fill="${fill}" tabindex="0" data-tip="${tip}" ${extra}/>`;
};

const { funnel, products, checkout_test: [oldPage, newPage], test_differences: change } = REPORT;
$("period").textContent = `Data from ${day(REPORT.first_day)} to ${day(REPORT.last_day, { day: "numeric", month: "short", year: "numeric" })}.`;

// Where visitors stop before they buy
{
  const steps = ["visits", "viewed", "added", "checkout", "purchased"];
  const moves = ["Visit → sees a product", "Product → adds to cart", "Cart → starts checkout", "Checkout → buys"];
  const names = { mobile: "Phone", desktop: "Desktop", tablet: "Tablet" };
  const rate = (f, i) => f[steps[i + 1]] / f[steps[i]];
  const phone = funnel.find((f) => f.device === "mobile"), desktop = funnel.find((f) => f.device === "desktop");
  const [onPhone, onDesktop] = [rate(phone, 3), rate(desktop, 3)];
  const share = (n) => `${Math.round(100 * n)}%`;

  $("h-funnel").textContent = `On phones, ${share(onPhone)} of checkouts end in an order. On desktop, ${share(onDesktop)} do`;
  $("funnel-text").textContent = `Most visitors stop before the cart, but that is almost the same on both devices ` +
    `(${share(rate(phone, 1))} and ${share(rate(desktop, 1))} go on). The difference is in the checkout, after the customer has started to buy.`;
  $("funnel-limits").textContent = (phone.broken_days ? `${phone.broken_days} phone days are left out, because the checkout step was not recorded on them ` +
    `and the store seemed to have more purchases than checkouts. ` : "") +
    `Tablets have few visits, so they are only in the table. Web analytics does not see every order, so these numbers show rates, not total sales.`;

  // Checkouts needed to see a rise of 5 points: 5% significance and 80% power, half of the visitors in each group.
  const goal = onPhone + 0.05, perDay = phone.checkout / phone.days;
  const each = (1.96 + 0.84) ** 2 * (onPhone * (1 - onPhone) + goal * (1 - goal)) / 0.05 ** 2;
  const testWeeks = Math.ceil((2 * each) / perDay / 7);
  $("funnel-action").innerHTML = `<strong>What to try:</strong> watch recordings of phone checkouts to find where people stop, fix one thing, ` +
    `and show the new checkout to half of the phone visitors. With ${whole(perDay)} phone checkouts a day, a rise from ${share(onPhone)} to ${share(goal)} ` +
    `needs a test of about ${testWeeks} weeks. The gap to desktop is not all lost sales: people may use phones to look and desktop to buy.`;

  const W = 880, row = 62, left = 200, h = 20, x = (value) => value * (W - left - 60);
  const body = moves.map((move, i) => `<text class="strong" x="0" y="${i * row + 30}">${move}</text>` +
    [[phone, "--phone"], [desktop, "--desktop"]].map(([f, color], n) => {
      const y = i * row + 5 + n * (h + 2), w = x(rate(f, i));
      return `<path d="M${left},${y}h${w - 4}q4,0 4,4v${h - 8}q0,4 -4,4h${4 - w}Z" fill="var(${color})" tabindex="0"
        data-tip="${names[f.device]}: ${move}\n${whole(f[steps[i + 1]])} of ${whole(f[steps[i]])} visits (${percent(100 * rate(f, i))})"/>
        <text class="strong" x="${left + w + 8}" y="${y + 15}">${share(rate(f, i))}</text>`;
    }).join("")).join("");
  $("c-funnel").innerHTML = svg(W, moves.length * row, "Share of visits that go on to each next step, phone and desktop. The table below has the numbers.", body);
  table("t-funnel", ["Device", "Visits", "Saw a product", "Added to cart", "Started checkout", "Bought", "Visits that bought"], funnel.map((f) =>
    [names[f.device], ...steps.map((step) => whole(f[step])), percent((100 * f.purchased) / f.visits)]));
}

// Products that are seen but rarely added to the cart
{
  const weak = products.filter((p) => p.is_weak), others = products.filter((p) => !p.is_weak), typical = products[0].typical_percent;
  const sum = (list, key) => list.reduce((total, p) => total + p[key], 0);
  $("products-text").textContent = weak.length
    ? `${weak.map((p) => p.name).join(", ")}: ${weak.length === 1 ? "this product gets" : `these ${weak.length} products get`} ` +
      `${percent((100 * sum(weak, "views")) / sum(products, "views"))} of all product views, but only ` +
      `${percent((100 * sum(weak, "added")) / sum(weak, "views"))} of those views end in the cart. For a typical product it is ${percent(typical)}. ` +
      `They need ${(sum(weak, "views") / sum(weak, "orders") / (sum(others, "views") / sum(others, "orders"))).toFixed(1)} times as many views as other products for each order.`
    : "No product with many views has a very low share of carts.";
  $("products-action").innerHTML = weak.length ? `<strong>What to try:</strong> check the price, photos, reviews and stock of ` +
    `${weak.length === 1 ? "this product" : "these products"} first, because the numbers show where the problem is and not why. ` +
    `Until then, give their place on the home page and in ads to products that people do add.` : "";

  const W = 880, H = 320, left = 44, right = 20, top = 12, bottom = 44;
  const maxX = Math.ceil(Math.max(...products.map((p) => p.views)) / 10000) * 10000;
  const maxY = Math.ceil(Math.max(...products.map((p) => p.cart_percent)) / 5) * 5;
  const x = (value) => left + (W - left - right) * (value / maxX), y = (value) => top + (H - top - bottom) * (1 - value / maxY);
  let body = "";
  for (let value = 0; value <= maxY; value += 5)
    body += `<line class="grid" x1="${left}" x2="${W - right}" y1="${y(value)}" y2="${y(value)}"/><text x="${left - 8}" y="${y(value) + 4}" text-anchor="end">${value}%</text>`;
  for (let value = 0; value <= maxX; value += 10000)
    body += `<text x="${x(value)}" y="${H - 24}" text-anchor="middle">${whole(value)}</text>`;
  body += `<text x="${(left + W - right) / 2}" y="${H - 4}" text-anchor="middle">Product views</text>`;
  body += products.map((p) => `<circle cx="${x(p.views)}" cy="${y(p.cart_percent)}" r="6" fill="var(${p.is_weak ? "--text" : "--lost"})"
    stroke="var(--surface)" stroke-width="2" tabindex="0" data-tip="${p.name}\n${whole(p.views)} views\n${percent(p.cart_percent)} added to cart\n${whole(p.orders)} orders"/>`).join("");
  // Names sit above their dot. If two dots are close, the next name goes below.
  let previous = null;
  body += [...weak].sort((a, b) => a.views - b.views).map((p) => {
    const below = previous && x(p.views) - x(previous.views) < 100;
    previous = below ? null : p;
    return `<text class="strong" x="${Math.min(x(p.views), W - 60)}" y="${y(p.cart_percent) + (below ? 22 : -12)}" text-anchor="middle">${p.name}</text>`;
  }).join("");
  $("c-products").innerHTML = svg(W, H, "Product views and share of views that end in the cart. The table below has the numbers.", body);
  table("t-products", ["Product", "Views", "Added to cart", "Added, %", "Orders"], products.map((p) =>
    [p.name + (p.is_weak ? " (check this one)" : ""), whole(p.views), whole(p.added), percent(p.cart_percent), whole(p.orders)]));
}

// The test: the old phone checkout against a shorter one
{
  const per100 = (page, key) => (100 * page[key]) / page.visitors;
  const points = (n) => `${n > 0.05 ? "+" : ""}${n.toFixed(1).replace("-0.0", "0.0").replace("-", "−")}`;
  const range = (d) => `${points(d.low)} to ${points(d.high)}`;
  const chance = (p) => (p < 0.001 ? "below 0.001" : p.toFixed(3));

  $("h-test").textContent = `The shorter checkout brought ${Math.round(change.orders.difference)} more orders per 100 visitors, ` +
    `but only ${Math.round(change.kept.difference)} more were kept`;
  $("test-text").textContent = `From ${day(oldPage.first_day)} to ${day(oldPage.last_day)}, each phone visitor who started the checkout was sent at random to ` +
    `the old page with six fields (${whole(oldPage.visitors)} visitors) or a new one with three fields and no detailed address (${whole(newPage.visitors)}). ` +
    `The rise in orders is clear. The rise in orders that were kept is not: it can be anything from about zero to ${change.kept.high.toFixed(1)}.`;
  const codRate = (page) => percent((100 * page.cod_returned) / page.cod_orders);
  $("test-reason").innerHTML = `<strong>Where the gain was lost:</strong> on the new page ${codRate(newPage)} of cash on delivery orders came back, ` +
    `against ${codRate(oldPage)} on the old one. Prepaid orders changed much less. A likely reason is the missing address, ` +
    `because the courier cannot find the customer, but this test cannot prove it.`;
  $("test-limits").textContent = "Returns are the ones known on 26 December, so some of the last orders may still come back. " +
    "The test length was planned for a rise in orders. A test of kept orders needs more visitors, because the rise is smaller.";

  const W = 880, row = 56, left = 200, h = 28, scale = (W - left - 170) / 50;
  const body = [[oldPage, "Old page, six fields"], [newPage, "New page, three fields"]].map(([page, name], i) => {
    const y = i * row + 8, kept = per100(page, "kept") * scale, back = per100(page, "returned") * scale;
    return `<text class="strong" x="0" y="${y + 19}">${name}</text>
      <rect x="${left}" y="${y}" width="${kept}" height="${h}" fill="var(--kept)" tabindex="0"
        data-tip="${name}\n${whole(page.kept)} orders kept (${per100(page, "kept").toFixed(1)} per 100 visitors)"/>
      <path d="M${left + kept + 2},${y}h${back - 6}q4,0 4,4v${h - 8}q0,4 -4,4h${6 - back}Z" fill="var(--lost)" tabindex="0"
        data-tip="${name}\n${whole(page.returned)} orders returned (${per100(page, "returned").toFixed(1)} per 100 visitors)"/>
      <text class="strong" x="${left + kept + back + 10}" y="${y + 19}">${Math.round(per100(page, "kept"))} kept, ${Math.round(per100(page, "returned"))} returned</text>`;
  }).join("");
  $("c-test").innerHTML = svg(W, 2 * row, "Orders kept and returned per 100 visitors, old and new page. The table below has the numbers.", body);

  const line = (name, part, total, d) =>
    [name, percent((100 * oldPage[part]) / oldPage[total]), percent((100 * newPage[part]) / newPage[total]), points(d.difference), range(d), chance(d.p_value)];
  table("t-test", ["Measure", "Old page", "New page", "Difference", "Range", "p-value"], [
    line("Visitors who ordered", "orders", "visitors", change.orders),
    line("Orders returned", "returned", "orders", change.returned),
    line("Cash on delivery orders returned", "cod_returned", "cod_orders", change.cod_returned),
    line("Prepaid orders returned", "prepaid_returned", "prepaid_orders", change.prepaid_returned),
    line("Visitors with an order that was kept", "kept", "visitors", change.kept),
    ["Average order", money(oldPage.average_order), money(newPage.average_order), "", "", ""],
  ]);
}

// One tooltip for every mark, by mouse or keyboard
const tip = $("tip");
function show(event) {
  const mark = event.target.closest?.("[data-tip]");
  tip.hidden = !mark;
  if (!mark) return;
  tip.textContent = mark.dataset.tip;
  const box = mark.getBoundingClientRect();
  const x = event.clientX || box.left + box.width / 2, y = event.clientY || box.top;
  tip.style.left = `${Math.max(8, Math.min(x + 12, innerWidth - tip.offsetWidth - 8))}px`;
  tip.style.top = `${Math.max(8, y - tip.offsetHeight - 10)}px`;
}
document.addEventListener("pointermove", show);
document.addEventListener("focusin", show);
document.addEventListener("focusout", () => { tip.hidden = true; });
