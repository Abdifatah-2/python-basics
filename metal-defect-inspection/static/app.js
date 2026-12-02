const $ = (selector) => document.querySelector(selector);
const form = $("#inspection-form");
const referenceInput = $("#reference-image");
const sampleInput = $("#sample-image");

function preview(input, image) {
  input.addEventListener("change", () => {
    const file = input.files[0];
    if (file) image.src = URL.createObjectURL(file);
  });
}

function fileToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error("Could not read the selected image."));
    reader.readAsDataURL(file);
  });
}

function filesToDataUrls(fileList) {
  return Promise.all(Array.from(fileList).map(fileToDataUrl));
}

function setVerdict(value) {
  const badge = $("#verdict");
  badge.textContent = value;
  badge.className = `verdict ${value.toLowerCase()}`;
}

async function loadProfiles(selectedValue = "") {
  const response = await fetch("/api/profiles", { cache: "no-store" });
  const data = await response.json();
  const select = $("#profile-select");
  select.innerHTML = '<option value="">Manual reference and thresholds</option>' +
    data.profiles.map((profile) => `<option value="${escapeHtml(profile.profile_id)}">${escapeHtml(profile.display_name)}</option>`).join("");
  select.value = selectedValue;
  referenceInput.required = !selectedValue;
}

async function loadHistory() {
  const response = await fetch("/api/recent", { cache: "no-store" });
  const data = await response.json();
  const body = $("#history-body");
  if (!data.inspections.length) {
    body.innerHTML = '<tr><td colspan="7">No inspections yet.</td></tr>';
    return;
  }
  body.innerHTML = data.inspections.map((item) => `
    <tr>
      <td>${item.id}</td>
      <td>${new Date(item.created_at).toLocaleString()}</td>
      <td>${escapeHtml(item.part_id)}</td>
      <td>${escapeHtml(item.operator)}</td>
      <td class="table-verdict ${item.verdict}">${item.verdict}</td>
      <td>${item.defect_count}</td>
      <td>${(item.defect_ratio * 100).toFixed(3)}%</td>
    </tr>`).join("");
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
  })[char]);
}

preview(referenceInput, $("#reference-preview"));
preview(sampleInput, $("#sample-preview"));
$("#refresh-history").addEventListener("click", () => loadHistory().catch(console.error));
$("#profile-select").addEventListener("change", (event) => {
  referenceInput.required = !event.target.value;
});

$("#run-calibration").addEventListener("click", async () => {
  const error = $("#form-error");
  const button = $("#run-calibration");
  const profileId = $("#profile-select").value;
  error.textContent = "";
  if (!profileId && !referenceInput.files[0]) {
    error.textContent = "Select a calibration profile or known-good reference first.";
    return;
  }
  if (!$("#calibration-good").files.length) {
    error.textContent = "Select at least one additional verified-good image.";
    return;
  }
  button.disabled = true;
  button.textContent = "Calibrating…";
  $("#system-status").textContent = "Calibration running";
  try {
    const response = await fetch("/api/calibrate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        profile_id: profileId,
        reference_image: referenceInput.files[0] ? await fileToDataUrl(referenceInput.files[0]) : null,
        good_images: await filesToDataUrls($("#calibration-good").files),
        defective_images: await filesToDataUrls($("#calibration-defective").files),
        minimum_defect_area: Number($("#minimum-defect-area").value),
        maximum_alignment_shift: Number($("#maximum-alignment-shift").value),
      }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Calibration failed.");
    $("#difference-threshold").value = result.recommended_config.difference_threshold;
    $("#maximum-defect-ratio").value = result.recommended_config.maximum_defect_ratio;
    $("#false-reject-rate").textContent = `${(result.metrics.false_reject_rate * 100).toFixed(2)}%`;
    $("#false-accept-rate").textContent = result.metrics.false_accept_rate === null
      ? "Need defects"
      : `${(result.metrics.false_accept_rate * 100).toFixed(2)}%`;
    $("#balanced-accuracy").textContent = result.metrics.balanced_accuracy === null
      ? "Need defects"
      : `${(result.metrics.balanced_accuracy * 100).toFixed(2)}%`;
    $("#validation-count").textContent = `${result.metrics.good_count} good / ${result.metrics.defect_count} defect`;
    $("#calibration-report").hidden = false;
    $("#system-status").textContent = "Calibration complete";
  } catch (exception) {
    error.textContent = exception.message;
    $("#system-status").textContent = "Calibration error";
  } finally {
    button.disabled = false;
    button.textContent = "Calculate recommended thresholds";
  }
});

$("#save-profile").addEventListener("click", async () => {
  const error = $("#form-error");
  error.textContent = "";
  if (!referenceInput.files[0]) {
    error.textContent = "Choose a known-good reference image before saving a profile.";
    return;
  }
  const profileId = $("#part-id").value.trim();
  if (!profileId) {
    error.textContent = "Enter a part ID to name the calibration profile.";
    return;
  }
  try {
    const response = await fetch("/api/profiles", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        profile_id: profileId,
        display_name: profileId,
        reference_image: await fileToDataUrl(referenceInput.files[0]),
        difference_threshold: Number($("#difference-threshold").value),
        minimum_defect_area: Number($("#minimum-defect-area").value),
        maximum_defect_ratio: Number($("#maximum-defect-ratio").value),
        maximum_alignment_shift: Number($("#maximum-alignment-shift").value),
      }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Could not save profile.");
    await loadProfiles(result.profile.profile_id);
    $("#system-status").textContent = `Profile ${result.profile.profile_id} saved`;
  } catch (exception) {
    error.textContent = exception.message;
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("#inspect-button");
  const error = $("#form-error");
  error.textContent = "";
  const profileId = $("#profile-select").value;
  if ((!profileId && !referenceInput.files[0]) || !sampleInput.files[0]) {
    error.textContent = "Select a calibration profile or reference image, plus a part image.";
    return;
  }
  button.disabled = true;
  button.textContent = "Inspecting…";
  $("#system-status").textContent = "Inspection running";
  try {
    const payload = {
      reference_image: referenceInput.files[0] ? await fileToDataUrl(referenceInput.files[0]) : null,
      sample_image: await fileToDataUrl(sampleInput.files[0]),
      profile_id: profileId,
      part_id: $("#part-id").value,
      operator: $("#operator").value,
      difference_threshold: Number($("#difference-threshold").value),
      minimum_defect_area: Number($("#minimum-defect-area").value),
      maximum_defect_ratio: Number($("#maximum-defect-ratio").value),
      maximum_alignment_shift: Number($("#maximum-alignment-shift").value),
      retain_images: $("#retain-images").checked,
    };
    const response = await fetch("/api/inspect", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Inspection request failed.");

    setVerdict(result.verdict);
    $("#overlay-image").src = result.overlay;
    $("#difference-image").src = result.difference_map;
    $("#defect-count").textContent = result.regions.length;
    $("#defect-ratio").textContent = `${(result.defect_ratio * 100).toFixed(3)}%`;
    $("#score").textContent = `${result.score.toFixed(1)}%`;
    $("#inspection-id").textContent = result.inspection_id;
    $("#alignment").textContent = `${result.alignment.x}, ${result.alignment.y} px`;
    $("#empty-result").hidden = true;
    $("#result-content").hidden = false;
    $("#system-status").textContent = "System ready";
    await loadHistory();
  } catch (exception) {
    error.textContent = exception.message;
    $("#system-status").textContent = "Inspection error";
  } finally {
    button.disabled = false;
    button.textContent = "Run inspection";
  }
});

fetch("/api/health")
  .then((response) => response.json())
  .then(() => Promise.all([loadHistory(), loadProfiles()]))
  .catch(() => { $("#system-status").textContent = "System unavailable"; });

