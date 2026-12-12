const $ = selector => document.querySelector(selector);
const labels = ["Intensity threshold", "Miles per gallon", "Minimum seconds",
  "Vibration limit (mm/s)", "Mean change", "Darkness threshold", "Target MPG",
  "Rated capacity (Ah)", "Mean change", "Question"];
let catalog, current, result, version = 0;
const element = (tag, text) => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};

function clearResults() {
  version++;
  result = null;
  $("#output").replaceChildren();
  $("#export").disabled = true;
  $("[role=alert]").textContent = "";
}

function select(name) {
  clearResults();
  current = name;
  const item = catalog[name];
  const index = Object.keys(catalog).indexOf(name);
  document.querySelectorAll("nav button").forEach((btn, i) =>
    btn.setAttribute("aria-current", i === index));
  $("h1").textContent = name;
  $("#kind").textContent = "EXPERIMENT " + String(index+1).padStart(2,"0") +
    " / " + (item.images.length ? "IMAGE ANALYSIS" : name === "AutoDoc" ? "RETRIEVAL" : "DATA ANALYSIS");
  $("#description").textContent = item.title;
  $("#hint").textContent = item.hint;
  $("#option").value = item.parameter;
  $("#label").textContent = labels[index];
  const inputs = $("#inputs");
  inputs.replaceChildren();
  if (item.images.length) {
    item.images.forEach((source, i) => {
      const row = element("div", "");
      row.className = "upload";
      const label = element("label", i === 0 && item.images.length === 2 ? "Reference" : "Test image");
      const image = new Image();
      image.src = source;
      image.alt = label.textContent;
      const file = document.createElement("input");
      file.id = label.htmlFor = "photo" + i;
      file.type = "file";
      file.accept = "image/png,image/jpeg";
      file.onchange = () => {
        if (image.src.startsWith("blob:")) URL.revokeObjectURL(image.src);
        image.src = file.files.length ? URL.createObjectURL(file.files[0]) : source;
      };
      row.append(image,file);
      inputs.append(label,row);
    });
  } else {
    const field = document.createElement("textarea");
    field.setAttribute("aria-label", name === "AutoDoc" ? "Manual" : "CSV data");
    field.value = item.sample;
    field.spellcheck = false;
    const upload = document.createElement("input");
    upload.type = "file";
    upload.accept = name === "AutoDoc" ? ".txt,.md" : ".csv";
    upload.setAttribute("aria-label","Import file");
    upload.onchange = async () => {
      if (upload.files.length) {
        field.value = await upload.files[0].text();
        if (field.isConnected) clearResults();
      }
    };
    inputs.append(field, upload);
  }
  analyze();
}

function render(data) {
  const output = $("#output");
  const metrics = element("div", "");
  metrics.id = "metrics";
  for (const [label, value] of Object.entries(data.metrics)) {
    const tile = element("div", label);
    tile.append(element("b", value));
    metrics.append(tile);
  }
  output.replaceChildren(metrics);
  if (data.image) {
    const image = new Image();
    image.src = data.image;
    image.alt = "Annotated inspection output";
    output.append(image);
  }
  const scroll = element("div", "");
  scroll.className = "scroll";
  const table = document.createElement("table");
  for (const [i,row] of [data.columns,...data.table].entries()) {
    const tr = table.insertRow();
    for (const value of row) tr.append(element(i ? "td" : "th", value));
  }
  scroll.append(table);
  output.append(scroll, element("p", data.note));
  $("#export").disabled = false;
}

function readFile(file) {
  return new Promise((resolve,reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error("Cannot read image"));
    reader.readAsDataURL(file);
  });
}

async function analyze() {
  clearResults();
  const ticket = version;
  try {
    const files = Array.from(document.querySelectorAll(".upload input"), f => f.files[0]);
    if (files.some(Boolean) && !files.every(Boolean)) throw Error("Choose both images for comparison.");
    const body = {name:current, option:$("#option").value, data:$("textarea")?.value,
      images:await Promise.all(files.filter(Boolean).map(readFile))};
    const response = await fetch("/run", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify(body)});
    const data = await response.json();
    if (ticket !== version) return;
    if (data.error) throw Error(data.error);
    result = data;
    render(data);
  } catch (error) {
    if (ticket === version) $("[role=alert]").textContent = error.message;
  }
}

$("#export").onclick = () => {
  const quote = value => {
    let text = String(value);
    if (typeof value === "string" && /^\s*[=+@-]/.test(text)) text = "'" + text;
    return '"' + text.replaceAll('"','""') + '"';
  };
  const csv = [result.columns,...result.table].map(row => row.map(quote).join(",")).join("\r\n");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([csv], {type:"text/csv;charset=utf-8"}));
  link.download = current + ".csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
$("#reset").onclick = () => select(current);
$("#run").onclick = analyze;
$("main").oninput = clearResults;
fetch("/catalog").then(r => r.json()).then(data => {
  catalog = data;
  Object.keys(data).forEach((name, i) => {
    const button = element("button", name);
    button.prepend(element("span", String(i+1).padStart(2,"0")));
    button.onclick = () => select(name);
    $("nav").append(button);
  });
  select("MetalGuard");
}).catch(() => $("[role=alert]").textContent = "Cannot load projects. Restart app.py and refresh.");
