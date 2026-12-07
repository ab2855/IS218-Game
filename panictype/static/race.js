"use strict";
const $ = (id) => document.getElementById(id);
const input = $("typing"), status = $("race-status");
const csrf = document.querySelector('meta[name="csrf-token"]').content;
let raceId = null, passage = "", buffer = "", events = [], active = false;
let began = 0, timer = null, correct = 0, attempts = 0, mistakes = 0;
let composing = false, blockedInput = false;
let shakeTimer = null, roamTimer = null, cleanFrom = 0;
let lastScare = null, soundContext = null, shadowTimer = null, faceIndex = 0;
const shadow = $("shadow");
const faces = Array.from(shadow.querySelectorAll(".scare-face"));
// Keep the fixed overlay outside the moving game screen.
document.body.appendChild(shadow);
const limit = Number($("race-root").dataset.limit) * 1000;
const pacer = Number($("race-root").dataset.pacer);
const guest = $("race-root").dataset.guest === "true";

async function api(path, data) {
  const response = await fetch(path, {
    method: "POST", headers: {"Content-Type": "application/json", "X-CSRFToken": csrf},
    body: JSON.stringify(data)
  });
  const result = await response.json().catch(() => ({error: "The server could not process the request."}));
  if (!response.ok) throw new Error(result.error || "Request failed. Reload and sign in again.");
  return result;
}

function draw() {
  const elapsed = performance.now() - began;
  $("time").textContent = (elapsed / 1000).toFixed(1) + "s";
  $("accuracy").textContent = (attempts ? correct / attempts * 100 : 100).toFixed(1) + "%";
  $("mistakes").textContent = String(mistakes);
  const progress = passage.startsWith(buffer) ? buffer.length : Math.max(0, buffer.length - 1);
  $("you-progress").value = progress / passage.length * 100;
  $("pacer-progress").value = Math.min(100, elapsed / (passage.length / 5 / pacer * 60000) * 100);
  const done = document.createElement("span");
  done.className = "done";
  done.textContent = passage.slice(0, progress);
  $("passage").replaceChildren(done, document.createTextNode(passage.slice(progress)));
  input.classList.toggle("invalid", !passage.startsWith(buffer));
  updateRoaming();
  if (elapsed >= limit && active) stopRace("Time is up. This race was canceled without saving.");
}

function scare() {
  const timestamp = performance.now() - began;
  // Selected outcome: keep the simple conditional; no Strategy layer is needed in this UI.
  if (!$("scares").checked || (lastScare !== null && timestamp - lastScare < 3000)) return;
  lastScare = timestamp;
  faces.forEach((face, index) => { face.hidden = index !== faceIndex % faces.length; });
  faceIndex++;
  shadow.hidden = false;
  document.body.classList.add("jump-shake");
  clearTimeout(shadowTimer);
  shadowTimer = setTimeout(() => {
    shadow.hidden = true;
  }, 220);
  clearTimeout(shakeTimer);
  shakeTimer = setTimeout(() => document.body.classList.remove("jump-shake"), 900);
  if ($("sound").checked && soundContext) {
    const oscillator = soundContext.createOscillator(), gain = soundContext.createGain();
    oscillator.frequency.value = 120;
    gain.gain.setValueAtTime(0.035, soundContext.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, soundContext.currentTime + 0.12);
    oscillator.connect(gain).connect(soundContext.destination);
    oscillator.start(); oscillator.stop(soundContext.currentTime + 0.13);
  }
}

function stopRoaming() {
  clearInterval(roamTimer); roamTimer = null;
  $("passage").classList.remove("roaming");
  $("passage").style.transform = "";
}

function movePassage() {
  const stage = $("passage-stage"), prompt = $("passage");
  // Keep the text inside its own frame; never cover the typing box or controls.
  const roomX = Math.max(0, stage.clientWidth - prompt.offsetWidth - 32);
  const roomY = Math.max(0, stage.clientHeight - prompt.offsetHeight - 32);
  prompt.style.transform = "translate(" + Math.round(Math.random() * roomX) + "px," +
    Math.round(Math.random() * roomY) + "px)";
}

function updateRoaming() {
  const cleanWords = Array.from(passage.matchAll(/\S+/g)).filter(
    word => word.index >= cleanFrom && word.index + word[0].length <= buffer.length).length;
  const allowed = active && $("moving-words").checked && passage.startsWith(buffer) &&
    cleanWords >= 2 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!allowed) { if (roamTimer !== null) stopRoaming(); return; }
  if (roamTimer === null) {
    $("passage").classList.add("roaming");
    movePassage();
    roamTimer = setInterval(movePassage, 1400);
  }
}

function freeze() {
  active = false; clearInterval(timer); input.disabled = true;
  $("stop").disabled = true; $("start").disabled = false;
  $("passage-choice").disabled = false; $("shadow").hidden = true;
  clearTimeout(shadowTimer); clearTimeout(shakeTimer); stopRoaming();
  document.body.classList.remove("jump-shake");
}

async function saveResult() {
  if (guest) {
    const elapsed = Math.max(1, performance.now() - began);
    const pacerTime = passage.length / 5 / pacer * 60000;
    $("guest-outcome").textContent = elapsed < pacerTime ? "You beat the shadow!" : elapsed === pacerTime ? "A perfect tie." : "The shadow got there first.";
    $("guest-stats").textContent = (correct / 5 / (elapsed / 60000)).toFixed(2) + " WPM · " + (correct / attempts * 100).toFixed(2) + "% accuracy · " + mistakes + " mistakes · " + (elapsed / 1000).toFixed(2) + " seconds";
    $("guest-result").hidden = false;
    status.textContent = "Guest race complete. This result was not saved.";
    $("guest-result").scrollIntoView({block: "nearest"});
    return;
  }
  $("retry").hidden = true; $("start").disabled = true;
  status.textContent = "Passage complete. Saving your result…";
  try {
    const result = await api("/api/races/" + raceId + "/finish", {events});
    window.location.assign(result.url);
  } catch (error) {
    status.textContent = error.message + " You can retry the same save request.";
    $("retry").hidden = false;
    $("start").disabled = false;
  }
}

async function stopRace(message) {
  freeze();
  status.textContent = message;
  if (guest) return;
  try { await api("/api/races/" + raceId + "/cancel", {}); }
  catch (error) { status.textContent += " " + error.message; }
}

$("start").addEventListener("click", async () => {
  $("start").disabled = true; $("retry").hidden = true;
  status.textContent = "Preparing your race…";
  $("guest-result").hidden = true;
  if ($("scares").checked && $("sound").checked) {
    try {
      soundContext = soundContext || new (window.AudioContext || window.webkitAudioContext)();
      await soundContext.resume();
    } catch { soundContext = null; }
  }
  try {
    const result = guest
      ? {id: null, passage: $("passage-choice").selectedOptions[0].dataset.passage}
      : await api("/api/races", {passage_id: $("passage-choice").value});
    raceId = result.id; passage = result.passage; buffer = ""; events = [];
    correct = attempts = mistakes = 0; cleanFrom = 0; lastScare = null; composing = blockedInput = false;
    clearTimeout(shakeTimer); document.body.classList.remove("jump-shake"); stopRoaming();
    input.value = ""; input.disabled = false; input.classList.remove("invalid");
    active = true; began = performance.now();
    $("stop").disabled = false; $("passage-choice").disabled = true;
    status.textContent = "Race started. Type carefully; correct errors with Backspace.";
    draw(); timer = setInterval(draw, 100); input.focus();
  } catch (error) { status.textContent = error.message; $("start").disabled = false; }
});

// Let the browser manage text entry: phone keyboards may commit a whole word,
// replace a suggestion, or finish composition without a one-character key event.
// Replay only the changed suffix as the same insert/delete rules the server checks.
function acceptValue() {
  if (composing) return;
  const next = input.value;
  if (!active || blockedInput) {
    input.value = buffer; blockedInput = false; return;
  }
  if (next === buffer) return;
  let shared = 0;
  while (shared < buffer.length && shared < next.length && buffer[shared] === next[shared]) shared++;
  for (let i = buffer.length; i > shared; i--) events.push({type: "delete"});
  buffer = buffer.slice(0, shared);
  for (const char of next.slice(shared)) {
    if (!passage.startsWith(buffer)) {
      status.textContent = "Remove the wrong character before continuing.";
      break;
    }
    if (events.length >= 4999) {
      stopRace("Too many edits. Start another race; no result was saved."); break;
    }
    attempts++;
    if (char === passage[buffer.length]) correct++;
    else { mistakes++; cleanFrom = buffer.length + 1; stopRoaming(); scare(); }
    events.push({type: "insert", char}); buffer += char;
  }
  input.value = buffer;
  input.setSelectionRange(buffer.length, buffer.length);
  input.scrollTop = input.scrollHeight;
  draw();
  if (active && buffer === passage) { freeze(); saveResult(); }
}

input.addEventListener("beforeinput", (event) => {
  blockedInput = !active || ["insertFromPaste", "insertFromDrop", "insertLineBreak", "insertParagraph", "historyUndo", "historyRedo"].includes(event.inputType);
  if (blockedInput) {
    event.preventDefault();
    status.textContent = "Type this paragraph yourself; paste, drop and undo are unavailable.";
  }
});
input.addEventListener("input", (event) => {
  if (["insertFromPaste", "insertFromDrop"].includes(event.inputType)) blockedInput = true;
  if (!event.isComposing) acceptValue();
});
input.addEventListener("compositionstart", () => { composing = true; });
input.addEventListener("compositionend", () => { composing = false; acceptValue(); });
input.addEventListener("paste", (event) => { event.preventDefault(); status.textContent = "Please type the passage; paste does not count."; });
input.addEventListener("drop", (event) => { event.preventDefault(); });
$("moving-words").addEventListener("change", updateRoaming);
$("stop").addEventListener("click", () => stopRace("Race stopped. No completed result was saved."));
$("retry").addEventListener("click", saveResult);
