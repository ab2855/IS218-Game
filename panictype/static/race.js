"use strict";
// 1. PAGE ELEMENTS AND SETTINGS — read controls, account mode and race limits.
const $ = (id) => document.getElementById(id);
const input = $("typing"), status = $("race-status");
const csrf = document.querySelector('meta[name="csrf-token"]').content;
// 2. RACE TRACKING — current race, typed text and events sent to the server.
let raceId = null, passage = "", buffer = "", events = [], active = false;
// Accuracy counts all insert attempts, including corrections; Backspace does not erase mistakes.
let began = 0, timer = null, correct = 0, attempts = 0, mistakes = 0;
let composing = false, blockedInput = false;
let shakeTimer = null, cleanFrom = 0;
let letterNodes = [];
// Shadow proximity is visual feedback; it never changes server scores or saved records.
let danger = 20, rewardedWords = new Set(), cleanWordBounds = new Map();
const PHOTO_MS = 2000, AFTER_PHOTO_SHAKE_MS = 5000;
const EFFECT_MS = PHOTO_MS + AFTER_PHOTO_SHAKE_MS;
let lastScare = null, soundContext = null, shadowTimer = null, faceIndex = 0;
// Background music is independent of scares and follows the shared Sound switch.
const music = $("race-music");
music.volume = 0.25;
function syncMusic() {
  if (active && $("sound").checked) {
    music.play().catch(() => { /* Browser audio restrictions must not interrupt typing. */ });
  } else {
    music.pause();
    if (!active) music.currentTime = 0;
  }
}
const shadow = $("shadow");
const faces = Array.from(shadow.querySelectorAll(".scare-face"));
// Keep the fixed overlay outside the moving game screen.
document.body.appendChild(shadow);
document.body.appendChild(document.querySelector(".light-wash"));
const limit = Number($("race-root").dataset.limit) * 1000;
const pacer = Number($("race-root").dataset.pacer);
const guest = $("race-root").dataset.guest === "true";

// 3. SERVER REQUESTS — signed-in saves use CSRF protection; guest play stays temporary.
async function api(path, data) {
  const response = await fetch(path, {
    method: "POST", headers: {"Content-Type": "application/json", "X-CSRFToken": csrf},
    body: JSON.stringify(data)
  });
  const result = await response.json().catch(() => ({error: "The server could not process the request."}));
  if (!response.ok) throw new Error(result.error || "Request failed. Reload and sign in again.");
  return result;
}

// 4. PASSAGE DISPLAY — build letters once so drawing statistics does not restart animation.
function buildPassage() {
  letterNodes = [];
  cleanWordBounds = new Map(Array.from(passage.matchAll(/\S+/g), word =>
    [word.index + word[0].length, word.index]));
  const prompt = $("passage");
  prompt.replaceChildren();
  let position = 0;
  for (const part of passage.split(/(\s+)/)) {
    if (!part) continue;
    if (/^\s+$/.test(part)) {
      prompt.appendChild(document.createTextNode(part)); position += part.length; continue;
    }
    const word = document.createElement("span");
    word.className = "passage-word";
    for (const char of part) {
      const letter = document.createElement("span");
      letter.className = "passage-letter"; letter.textContent = char;
      // Different offsets and durations let each letter move on its own.
      letter.style.setProperty("--dx", ((position * 7) % 21 - 10) + "px");
      letter.style.setProperty("--dy", ((position * 11) % 25 - 12) + "px");
      letter.style.setProperty("--tilt", ((position * 3) % 13 - 6) + "deg");
      letter.style.setProperty("--drift-time", (2200 + (position % 7) * 190) + "ms");
      letter.style.setProperty("--drift-delay", -(position % 9) * 170 + "ms");
      letterNodes.push({node: letter, position}); word.appendChild(letter); position++;
    }
    prompt.appendChild(word);
  }
}

// 5. LIVE ACCURACY, MISTAKES, TIME AND RACE PROGRESS — display hints, not trusted scores.
function draw() {
  const elapsed = performance.now() - began;
  $("time").textContent = (elapsed / 1000).toFixed(1) + "s";
  $("accuracy").textContent = (attempts ? correct / attempts * 100 : 100).toFixed(1) + "%";
  $("mistakes").textContent = String(mistakes);
  const progress = passage.startsWith(buffer) ? buffer.length : Math.max(0, buffer.length - 1);
  $("you-progress").value = progress / passage.length * 100;
  $("pacer-progress").value = Math.min(100, elapsed / (passage.length / 5 / pacer * 60000) * 100);
  letterNodes.forEach(({node, position}) => node.classList.toggle("done", position < progress));
  input.classList.toggle("invalid", !passage.startsWith(buffer));
  updateLetterMotion();
  if (elapsed >= limit && active) stopRace("Time is up. This race was canceled without saving.");
}

// 6. SCARE EFFECTS — 2 seconds of photo + 5 more seconds of shaking; no overlapping scares.
function stopEffects() {
  clearTimeout(shadowTimer); clearTimeout(shakeTimer);
  shadow.hidden = true;
  document.body.classList.remove("jump-shake", "light-pulse");
}

function scare() {
  const timestamp = performance.now() - began;
  // Selected outcome: keep the simple conditional; no Strategy layer is needed in this UI.
  if (!$("scares").checked || (lastScare !== null && timestamp - lastScare < Math.max(3000, EFFECT_MS))) return;
  lastScare = timestamp;
  faces.forEach((face, index) => { face.hidden = index !== faceIndex % faces.length; });
  faceIndex++;
  shadow.hidden = false;
  document.body.classList.add("jump-shake");
  document.body.classList.toggle("light-pulse", $("light-pulse").checked);
  clearTimeout(shadowTimer);
  shadowTimer = setTimeout(() => {
    shadow.hidden = true;
  }, PHOTO_MS);
  clearTimeout(shakeTimer);
  shakeTimer = setTimeout(stopEffects, EFFECT_MS);
  if ($("sound").checked && soundContext) {
    const oscillator = soundContext.createOscillator(), gain = soundContext.createGain();
    oscillator.frequency.value = 120;
    gain.gain.setValueAtTime(0.035, soundContext.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, soundContext.currentTime + 0.12);
    oscillator.connect(gain).connect(soundContext.destination);
    oscillator.start(); oscillator.stop(soundContext.currentTime + 0.13);
  }
}

// 7. INDEPENDENT LETTER MOTION — two clean words enable it; errors and reduced motion stop it.
function stopLetterMotion() {
  $("passage").classList.remove("letters-moving");
}

function updateLetterMotion() {
  const cleanWords = Array.from(passage.matchAll(/\S+/g)).filter(
    word => word.index >= cleanFrom && word.index + word[0].length <= buffer.length).length;
  const allowed = active && $("moving-letters").checked && passage.startsWith(buffer) &&
    cleanWords >= 2 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  $("passage").classList.toggle("letters-moving", allowed);
}

// 7b. APPROACHING SHADOW — mistakes add proximity; each new clean word pushes it back.
function renderDanger() {
  $("danger-panel").hidden = !$("approaching-shadow").checked;
  $("danger-meter").value = danger;
  const level = danger < 35 ? "Distant" : danger < 70 ? "Watching" : danger < 100 ? "Close" : "Very close";
  $("danger-state").textContent = active ? level + " · " + danger + " / 100" : "Start a race to face the shadow.";
  const figure = $("approaching-figure");
  figure.style.setProperty("--shadow-x", (86 - danger * 0.5) + "%");
  figure.style.setProperty("--shadow-scale", String(0.5 + danger * 0.005));
  figure.style.setProperty("--shadow-opacity", String(0.55 + danger * 0.004));
}

function changeDanger(amount) {
  danger = Math.max(0, Math.min(100, danger + amount));
  renderDanger();
}

function rewardCleanWord() {
  const end = buffer.length, start = cleanWordBounds.get(end);
  if (start === undefined || start < cleanFrom || rewardedWords.has(end) || !passage.startsWith(buffer)) return;
  // Remember word positions so deleting/retyping the same word cannot earn extra relief.
  rewardedWords.add(end);
  changeDanger(-8);
}

// 8. STOP AND RESET — every effect is canceled on stop, timeout, replay or completion.
function freeze() {
  active = false; syncMusic(); clearInterval(timer); input.disabled = true;
  $("stop").disabled = true; $("start").disabled = false;
  $("passage-choice").disabled = false; $("shadow").hidden = true;
  stopEffects(); stopLetterMotion(); renderDanger();
}

// 9. RESULTS — guest summary is temporary; the server validates and stores account results.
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

// 10. STARTING A RACE — reset counters and effects before enabling typing.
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
    correct = attempts = mistakes = 0; danger = 20; rewardedWords.clear(); cleanFrom = 0; lastScare = null; composing = blockedInput = false;
    stopEffects(); stopLetterMotion(); buildPassage();
    input.value = ""; input.disabled = false; input.classList.remove("invalid");
    active = true; began = performance.now(); syncMusic();
    $("stop").disabled = false; $("passage-choice").disabled = true;
    status.textContent = "Race started. Type carefully; correct errors with Backspace.";
    renderDanger(); draw(); timer = setInterval(draw, 100); input.focus();
  } catch (error) { status.textContent = error.message; $("start").disabled = false; }
});

// 11. TYPING AND ACCURACY TRACKING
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
    else { mistakes++; cleanFrom = buffer.length + 1; changeDanger(20); stopLetterMotion(); scare(); }
    events.push({type: "insert", char}); buffer += char;
    rewardCleanWord();
  }
  input.value = buffer;
  input.setSelectionRange(buffer.length, buffer.length);
  input.scrollTop = input.scrollHeight;
  draw();
  if (active && buffer === passage) { freeze(); saveResult(); }
}

// 12. INPUT CONTROLS — support phone composition while preventing paste/drop shortcuts.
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
$("approaching-shadow").addEventListener("change", renderDanger);
renderDanger();

$("sound").addEventListener("change", syncMusic);
window.addEventListener("pagehide", () => music.pause());

// 13. EFFECT SWITCHES — users can immediately stop a running effect.
$("moving-letters").addEventListener("change", updateLetterMotion);
$("scares").addEventListener("change", () => { if (!$("scares").checked) stopEffects(); });
$("light-pulse").addEventListener("change", () => { if (!$("light-pulse").checked) document.body.classList.remove("light-pulse"); });
$("stop").addEventListener("click", () => stopRace("Race stopped. No completed result was saved."));
$("retry").addEventListener("click", saveResult);
