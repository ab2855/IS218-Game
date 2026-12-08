"use strict";
// FUTURISTIC HUD PRESENTATION — CSS scenery, shared chase track and end-of-race feedback.
document.body.classList.add("horror-race");
const room = document.createElement("div");
room.className = "neon-world"; room.setAttribute("aria-hidden", "true");
room.innerHTML = '<div class="neon-grid"></div><div class="hud-orbit"><i></i><b></b></div><div class="signal-lines"></div>';
document.body.prepend(room);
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
// TARGET CHALLENGE — client-side distraction; never changes saved race scoring.
const TARGET_MS = 3000, FLIP_MS = 3000;
let hopTimer = null, popTimer = null;
let targetTimer = null, flipTimer = null, targetDeadline = 0, targetRemaining = TARGET_MS;
let targetPending = false, targetOpen = false, scareRunning = false, cleanTargetWords = 0;
const seenTargetWords = new Set();
const target = $("race-target"), targetStatus = $("target-status");
// Bubble hops stay inside the visible screen, above the typing field.
const bubblePop = $("bubble-pop");
document.body.appendChild(target); document.body.appendChild(bubblePop);
function moveBubble() {
  const view = window.visualViewport;
  const width = view ? view.width : window.innerWidth;
  const height = view ? view.height : window.innerHeight;
  const size = target.getBoundingClientRect().width || 96;
  const topOfInput = input.getBoundingClientRect().top;
  const maxX = Math.max(8, width - size - 8);
  const maxY = Math.max(8, Math.min(height - size - 8, topOfInput - size - 12));
  target.style.left = (8 + Math.random() * (maxX - 8)) + "px";
  target.style.top = (8 + Math.random() * (maxY - 8)) + "px";
}
function startBubbleHops() {
  clearInterval(hopTimer); moveBubble();
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  hopTimer = setInterval(() => {
    if (targetOpen && !target.hidden && !target.matches(":hover") && document.activeElement !== target) moveBubble();
  }, 750);
}
function resetTarget() {
  clearTimeout(targetTimer); clearTimeout(flipTimer); clearInterval(hopTimer); clearTimeout(popTimer);
  bubblePop.hidden = true;
  targetPending = targetOpen = false; targetRemaining = TARGET_MS; cleanTargetWords = 0;
  seenTargetWords.clear(); target.hidden = true; targetStatus.textContent = "";
  $("passage").classList.remove("upside-down");
}
function pauseTarget() {
  if (!targetOpen || target.hidden) return;
  targetRemaining = Math.max(0, targetDeadline - performance.now());
  clearTimeout(targetTimer); clearInterval(hopTimer); target.hidden = true;
  targetStatus.textContent = "Target paused during the scare.";
}
function missTarget() {
  clearInterval(hopTimer);
  targetOpen = false; target.hidden = true; targetRemaining = TARGET_MS;
  if (!active) return;
  $("passage").classList.add("upside-down");
  targetStatus.textContent = "Missed! Passage upside down for 3 seconds.";
  clearTimeout(flipTimer);
  flipTimer = setTimeout(() => {
    $("passage").classList.remove("upside-down");
    targetStatus.textContent = "";
    updateTarget();
  }, FLIP_MS);
}
function updateTarget() {
  if (!active || scareRunning || $("passage").classList.contains("upside-down")) return;
  if (!targetOpen && targetPending) {
    targetPending = false; targetOpen = true; targetRemaining = TARGET_MS;

  }
  if (!targetOpen) return;
  if (target.hidden) {
    target.hidden = false;
    startBubbleHops();
    targetDeadline = performance.now() + targetRemaining;
    targetTimer = setTimeout(missTarget, targetRemaining);
  }
  targetStatus.textContent = "Hit the target: " + Math.max(0, (targetDeadline - performance.now()) / 1000).toFixed(1) + "s";
}
function countTargetWords() {
  if (!passage.startsWith(buffer)) return;
  for (const word of passage.matchAll(/\S+/g)) {
    const end = word.index + word[0].length;
    if (word.index < cleanFrom || end > buffer.length || seenTargetWords.has(end)) continue;
    seenTargetWords.add(end);
    cleanTargetWords++;
    if (cleanTargetWords % 3 === 0) targetPending = true;
  }
}
// Prevent pointer/touch focus loss so the phone keyboard and typing stay available.
target.addEventListener("pointerenter", () => clearInterval(hopTimer));
target.addEventListener("pointerdown", event => { event.preventDefault(); clearInterval(hopTimer); hitBubble(); });
window.addEventListener("resize", () => { if (targetOpen && !target.hidden) moveBubble(); });
function hitBubble() {
  if (!active || !targetOpen || target.hidden || scareRunning) return;
  if (performance.now() >= targetDeadline) { clearTimeout(targetTimer); missTarget(); return; }
  const bounds = target.getBoundingClientRect();
  bubblePop.style.left = bounds.left + "px"; bubblePop.style.top = bounds.top + "px";
  bubblePop.style.width = bounds.width + "px"; bubblePop.style.height = bounds.height + "px";
  clearTimeout(popTimer); bubblePop.hidden = false;
  popTimer = setTimeout(() => { bubblePop.hidden = true; }, 240);
  clearInterval(hopTimer);
  clearTimeout(targetTimer); targetOpen = false; target.hidden = true; targetRemaining = TARGET_MS;
  targetStatus.textContent = "Pop! Bubble hit!";
  input.focus({preventScroll: true});
}
target.addEventListener("click", hitBubble);

const PHOTO_MS = 1200, AFTER_PHOTO_SHAKE_MS = 5000;
const EFFECT_MS = PHOTO_MS + AFTER_PHOTO_SHAKE_MS;
let lastScare = null, shadowTimer = null;
let photoBag = [], previousFace = -1;
// Shuffle each full set; every image appears before the set repeats, with no back-to-back repeat.
function nextScareFace() {
  if (!photoBag.length) {
    photoBag = faces.map((_, index) => index);
    for (let i = photoBag.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [photoBag[i], photoBag[j]] = [photoBag[j], photoBag[i]];
    }
    const last = photoBag.length - 1;
    if (last > 0 && photoBag[last] === previousFace) {
      [photoBag[0], photoBag[last]] = [photoBag[last], photoBag[0]];
    }
  }
  previousFace = photoBag.pop();
  return previousFace;
}
// Background music is independent of scares and follows the shared Sound switch.
const music = $("race-music");
const scream = $("jump-sound");
const reaction = $("reaction-sound");
reaction.volume = 0.5;
scream.volume = 0.5;
// The scream never loops and only accompanies the visible scare photo.
function stopScream() {
  for (const audio of [scream, reaction]) { audio.pause(); audio.currentTime = 0; }
}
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
  $("you-runner").style.left = (6 + Math.min(100, $("you-progress").value) * .88) + "%";
  $("shadow-runner").style.left = (6 + $("pacer-progress").value * .88) + "%";
  letterNodes.forEach(({node, position}) => node.classList.toggle("done", position < progress));
  input.classList.toggle("invalid", !passage.startsWith(buffer));
  updateLetterMotion(); updateTarget();
  if (elapsed >= limit && active) stopRace("Time is up. This race was canceled without saving.");
}

// 6. SCARE EFFECTS — 1.2 seconds of photo + 5 more seconds of shaking; no overlapping scares.
function stopEffects() {
  clearTimeout(shadowTimer); clearTimeout(shakeTimer);
  stopScream();
  shadow.hidden = true;
  document.body.classList.remove("jump-shake", "light-pulse");
  scareRunning = false;
  if (active) updateTarget();
}

function scare() {
  const timestamp = performance.now() - began;
  // Selected outcome: keep the simple conditional; no Strategy layer is needed in this UI.
  if (lastScare !== null && timestamp - lastScare < EFFECT_MS) return;
  lastScare = timestamp;
  scareRunning = true; pauseTarget();
  const selectedFace = nextScareFace();
  const scareAudio = faces[selectedFace].dataset.sound === "reaction" ? reaction : scream;
  faces.forEach((face, index) => { face.hidden = index !== selectedFace; });
  shadow.hidden = false;
  document.body.classList.add("jump-shake");
  clearTimeout(shadowTimer);
  shadowTimer = setTimeout(() => {
    stopScream();
    shadow.hidden = true;
    document.body.classList.add("light-pulse");
  }, PHOTO_MS);
  clearTimeout(shakeTimer);
  shakeTimer = setTimeout(stopEffects, EFFECT_MS);
  if ($("sound").checked) {
    stopScream();
    scareAudio.play().catch(() => { /* Audio restrictions must not block the race. */ });
  }
}

// 7. INDEPENDENT LETTER MOTION — two clean words enable it; errors and reduced motion stop it.
function stopLetterMotion() {
  $("passage").classList.remove("letters-moving");
}

function updateLetterMotion() {
  const cleanWords = Array.from(passage.matchAll(/\S+/g)).filter(
    word => word.index >= cleanFrom && word.index + word[0].length <= buffer.length).length;
  const allowed = active && passage.startsWith(buffer) &&
    cleanWords >= 2 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  $("passage").classList.toggle("letters-moving", allowed);
}

// 8. STOP AND RESET — every effect is canceled on stop, timeout, replay or completion.
function freeze() {
  active = false; document.body.classList.remove("race-active"); $("how-to-open").disabled = false; syncMusic(); clearInterval(timer); input.disabled = true;
  $("stop").disabled = true; $("start").disabled = false;
  $("passage-choice").disabled = false; $("shadow").hidden = true;
  stopEffects(); stopLetterMotion(); resetTarget();
}

// 9. RESULTS — guest summary is temporary; the server validates and stores account results.
async function saveResult() {
  if (guest) {
    const elapsed = Math.max(1, performance.now() - began);
    const pacerTime = passage.length / 5 / pacer * 60000;
    $("guest-outcome").textContent = elapsed < pacerTime ? "YOU ESCAPED." : elapsed === pacerTime ? "A CLOSE CALL." : "THE SHADOW CAUGHT YOU.";
    $("guest-result").classList.toggle("caught", elapsed > pacerTime);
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

  try {
    const result = guest
      ? {id: null, passage: $("passage-choice").selectedOptions[0].dataset.passage}
      : await api("/api/races", {passage_id: $("passage-choice").value});
    raceId = result.id; passage = result.passage; buffer = ""; events = [];
    correct = attempts = mistakes = 0; cleanFrom = 0; lastScare = null; composing = blockedInput = false;
    resetTarget(); stopEffects(); stopLetterMotion(); buildPassage();
    input.value = ""; input.disabled = false; input.classList.remove("invalid");
    active = true; document.body.classList.add("race-active"); $("how-to-open").disabled = true; began = performance.now(); syncMusic();
    $("stop").disabled = false; $("passage-choice").disabled = true;
    status.textContent = "The chase has started. Keep your hands steady.";
    draw(); timer = setInterval(draw, 100); input.focus();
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
    else { mistakes++; cleanFrom = buffer.length + 1; cleanTargetWords = 0; stopLetterMotion(); scare(); }
    events.push({type: "insert", char}); buffer += char;
    countTargetWords();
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

$("sound").addEventListener("change", () => { syncMusic(); if (!$("sound").checked) stopScream(); });
window.addEventListener("pagehide", () => { music.pause(); stopScream(); });

// 13. RACE CONTROLS — Stop cancels all effects immediately.
$("stop").addEventListener("click", () => stopRace("Race stopped. No completed result was saved."));
$("retry").addEventListener("click", saveResult);

// PRE-PLAY GUIDE — show before the first race on each page visit; reopening never starts a race.
const howTo = $("how-to-play");
$("how-to-close").addEventListener("click", () => howTo.close());
$("how-to-open").addEventListener("click", () => howTo.showModal());
howTo.addEventListener("close", () => { if (!active) $("start").focus(); });
howTo.showModal();

$("play-again").addEventListener("click", () => { $("start").click(); input.scrollIntoView({block: "center", behavior: "instant"}); });

