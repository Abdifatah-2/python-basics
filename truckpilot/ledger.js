"use strict";
const Ledger = (() => {
  const states = "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(" ");
  function number(value, digits = 2) {
    const s = String(value).trim();
    if (!new RegExp("^\\d{1,7}(?:\\.\\d{1," + digits + "})?$").test(s))
      throw Error("Use nonnegative numbers with up to " + digits + " decimals.");
    return Math.round(Number(s) * 10**digits);
  }
  function parse(row) {
    const {date, state} = row;
    const trip = String(row.trip ?? "").trim().toUpperCase();
    if (!/^[A-Z0-9][A-Z0-9_-]{0,23}$/.test(trip)) throw Error("Use a short load ID with letters, digits, hyphens or underscores.");
    if (!/^20\d\d-\d\d-\d\d$/.test(date) || !Number.isFinite(Date.parse(date)) ||
        new Date(date).toISOString().slice(0,10) !== date) throw Error("Choose a valid date from 2000 to 2099.");
    if (!states.includes(state)) throw Error("Choose a US state or DC.");
    const r = {date, trip, state};
    for (const k of ["loaded","empty","fuel","revenue","other"]) r[k] = number(row[k])/100;
    r.gallons = number(row.gallons,3)/1000;
    if (!r.loaded && !r.empty && !r.fuel && !r.revenue && !r.other && !r.gallons)
      throw Error("Enter some miles, fuel, revenue or costs.");
    return r;
  }
  function validate(rows) {
    if (!Array.isArray(rows) || rows.length > 10000) throw Error("Expected up to 10,000 entries.");
    return rows.map(parse);
  }
  function quarter(date) {
    return date.slice(0,4)+" Q"+Math.ceil(Number(date.slice(5,7))/3);
  }
  function summarize(rows) {
    const total = {loaded:0, empty:0, gallons:0, fuel:0, other:0, revenue:0};
    for (const r of rows) for (const k of Object.keys(total))
      total[k] += number(r[k], k === "gallons" ? 3 : 2);
    total.net = total.revenue-total.fuel-total.other;
    const distance = total.loaded+total.empty;
    total.perMile = distance ? total.net/distance : null;
    total.emptyShare = distance ? total.empty/distance : null;
    total.miles = distance/100;
    for (const k of ["loaded","empty","fuel","other","revenue","net"]) total[k] /= 100;
    total.gallons /= 1000;
    return total;
  }
  function grouped(rows,key) {
    const buckets = new Map();
    for (const row of rows) {
      if (!buckets.has(row[key])) buckets.set(row[key],[]);
      buckets.get(row[key]).push(row);
    }
    return [...buckets].map(([id,list])=>({id,...summarize(list)})).sort((a,b)=>b.miles-a.miles);
  }
  function quote(raw) {
    const [loaded,empty,mpg,price,costs,offer,target] =
      ["loaded","empty","mpg","price","costs","offer","target"].map(k=>number(raw[k])/100);
    if (!loaded || !mpg) throw Error("Loaded miles and MPG must be positive.");
    const miles = loaded+empty;
    const fuel = miles/mpg*price;
    const minimum = costs+fuel+target*miles;
    return {miles, fuel, minimum, margin:offer-costs-fuel, gap:offer-minimum};
  }
  function csv(rows) {
    const keys = ["date","trip","state","loaded","empty","gallons","fuel","revenue","other"];
    return [keys.join(","),...validate(rows).map(r=>keys.map(k=>r[k]).join(","))].join("\r\n");
  }
  return {states,parse,validate,quarter,summarize,grouped,quote,csv};
})();
if (typeof module !== "undefined") module.exports = Ledger;
