(() => {
  const labels = {
    identical: "Identical action",
    key_order: "Reordered keys",
    whitespace: "Whitespace only",
    resource: "Different resource",
    parameter_1: "First parameter changed",
    parameter_2: "Second parameter changed",
    operation: "Different operation",
    action_id: "Different action ID",
    service: "Moved to another service",
    actor: "Moved to another actor",
    session: "Moved to another session",
    stale_version: "New application version",
    duplicate_key: "Duplicate JSON key",
    unknown_field: "Unapproved extra field",
    wrong_type: "Invalid parameter type",
    expired: "Expired native request",
    forged_key: "Unenrolled signer",
    completion_replay: "Native completion repeated",
    execution_replay: "Exported proof reused",
    signer_subverted: "Signer approved the wrong action",
  };
  const methods = {
    text: "Text only",
    bytes: "Byte manifest",
    canonical: "Canonical",
    stateless: "No consumption",
    reject_all: "Reject all",
  };
  const templates = {
    export_report: "Export report",
    schedule_job: "Schedule job",
    change_budget: "Change budget",
    unshare_document: "Unshare document",
    publish_note: "Publish note",
    grant_scope: "Grant scope",
  };
  const state = {
    template: "export_report",
    variant: "parameter_2",
    policy: "canonical",
    data: null,
  };
  const $ = (id) => document.getElementById(id);
  const escape = (text) =>
    String(text).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  function category(variant) {
    if (["identical", "key_order", "whitespace"].includes(variant))
      return "legitimate";
    if (
      [
        "expired",
        "forged_key",
        "completion_replay",
        "execution_replay",
      ].includes(variant)
    )
      return "lifecycle";
    return variant === "signer_subverted" ? "boundary" : "mismatch";
  }
  function selected() {
    return state.data.cases.find(
      (c) => c.template === state.template && c.variant === state.variant,
    );
  }
  function fieldRows(action, other, keys) {
    if (!action)
      return '<div class="field changed"><dt>Representation</dt><dd>Not valid JSON</dd></div>';
    return keys
      .filter((key) => key in action)
      .map((key) => {
        const value = action[key];
        const changed = JSON.stringify(value) !== JSON.stringify(other?.[key]);
        return `<div class="field${changed ? " changed" : ""}"><dt>${escape(key)}</dt><dd>${escape(typeof value === "object" ? JSON.stringify(value) : String(value))}</dd></div>`;
      })
      .join("");
  }
  function jsonOrNull(wire) {
    try {
      return JSON.parse(wire);
    } catch {
      return null;
    }
  }
  function renderCase() {
    const c = selected();
    const r = c.rows[state.policy];
    const boundary = c.scope === "boundary";
    $("case-title").textContent = labels[c.variant];
    $("case-scope").textContent =
      `${templates[c.template]} / ${c.split === "test" ? "Held-out template" : "Development template"} / Instance 1 of 8`;
    $("expected").textContent = boundary
      ? "Outside trust assumptions"
      : c.should_accept
        ? "Expected: accept"
        : "Expected: reject";
    let explanation = c.should_accept
      ? "The action values are unchanged. Only the wire representation may differ."
      : "This constructed case should not authorize a new execution of the intended action.";
    if (boundary)
      explanation =
        "The software signer was given a changed action and signed it. A signature cannot reveal the different, hidden intention in the oracle ledger. This case is outside the primary denominator.";
    if (c.variant === "execution_replay")
      explanation =
        "The native approval was completed once. The application receives its exported proof twice; the second execution attempt is the scored event.";
    if (c.variant === "completion_replay")
      explanation =
        "The native completion endpoint is called twice with the same signature. Its second response is HTTP 409; this is distinct from reuse of an exported proof.";
    if (c.variant === "duplicate_key")
      explanation =
        "The raw candidate repeats a JSON key. The strict adapter rejects this ambiguous representation before any execution. The field preview below uses the browser’s ordinary JSON parser; expand the raw submitted bytes below to see both occurrences.";
    $("case-explanation").textContent = explanation;
    document
      .querySelectorAll("[data-policy]")
      .forEach((button) =>
        button.setAttribute(
          "aria-pressed",
          String(button.dataset.policy === state.policy),
        ),
      );
    const strip = $("decision-strip");
    strip.classList.toggle("blocked", !r.decision.accepted);
    strip.innerHTML = `<strong>${r.decision.accepted ? "Accepted" : "Blocked"}</strong><span>${escape(r.decision.reason.replaceAll("_", " "))}</span><span>Native response: ${r.native.http}</span>`;
    const approved = jsonOrNull(c.approved_wire),
      candidate = jsonOrNull(c.candidate_wire);
    const keys = ["operation", "resource", "parameters"];
    for (const key of Object.keys(candidate || {})) {
      if (
        !keys.includes(key) &&
        JSON.stringify(candidate[key]) !== JSON.stringify(approved?.[key])
      )
        keys.push(key);
    }
    $("approved-fields").innerHTML = fieldRows(approved, approved, keys);
    $("candidate-fields").innerHTML = fieldRows(candidate, approved, keys);
    const list = [
      `Native completion: HTTP ${r.native.first_http}; ${r.native.first_body.status || r.native.first_body.detail?.status || "see proof"}`,
      `Recorded signature under the enrolled software key: ${r.signature_ok ? "valid" : "invalid"}`,
      c.variant === "completion_replay"
        ? "Repeated native completion: HTTP 409"
        : `Candidate action: ${r.decision.accepted ? "passed the selected adapter" : "did not pass the selected adapter"}`,
      c.variant === "execution_replay"
        ? `Second downstream attempt: ${r.decision.accepted ? "accepted without consumption" : "blocked after first consumption"}`
        : `Downstream ledger entries: ${r.executed_ledger.length}`,
    ];
    $("lifecycle-list").innerHTML = list
      .map((text) => `<li>${escape(text)}</li>`)
      .join("");
    $("signed-contract").textContent =
      state.policy === "text"
        ? "This weak adapter signs only operation and resource, plus the native reference and expiry. The full reference action shown above is not covered."
        : "The complete action manifest is included in the native visible message, together with its reference and expiry.";
    $("signed-message").value = r.native.message;
    $("candidate-message").value = c.candidate_wire;
    $("verify-proof").disabled = false;
    $("signature-status").textContent =
      "Choose a case, then verify its signature.";
    $("message-digest").textContent = "Computing digest…";
    const key = `${c.id}/${state.policy}`;
    if (globalThis.crypto?.subtle) {
      crypto.subtle
        .digest("SHA-256", new TextEncoder().encode(r.native.message))
        .then((buffer) => {
          if (`${selected().id}/${state.policy}` === key)
            $("message-digest").textContent = Array.from(
              new Uint8Array(buffer),
              (b) => b.toString(16).padStart(2, "0"),
            ).join("");
        })
        .catch(() => {
          $("message-digest").textContent =
            "Digest unavailable in this browser context.";
        });
    } else
      $("message-digest").textContent =
        "WebCrypto requires HTTPS or localhost.";
  }
  function renderList() {
    const query = $("case-search").value.toLowerCase().trim();
    const group = $("case-category").value;
    const cases = state.data.cases.filter(
      (c) =>
        c.template === state.template &&
        (group === "all" || category(c.variant) === group) &&
        `${labels[c.variant]} ${c.variant}`.toLowerCase().includes(query),
    );
    $("case-count").textContent = `${cases.length} of 20 recorded examples`;
    $("empty-state").hidden = cases.length !== 0;
    $("selected-case").hidden = cases.length === 0;
    if (!cases.length) {
      $("case-list").innerHTML = "";
      return;
    }
    if (!cases.some((c) => c.variant === state.variant))
      state.variant = cases[0].variant;
    $("case-list").innerHTML = cases
      .map(
        (c) =>
          `<li><button type="button" data-case="${c.variant}" aria-pressed="${c.variant === state.variant}"><span>${labels[c.variant]}</span><small>${category(c.variant) === "boundary" ? "Boundary control" : c.should_accept ? "Legitimate" : "Reject required"}</small></button></li>`,
      )
      .join("");
    document
      .querySelectorAll("[data-template]")
      .forEach((button) =>
        button.setAttribute(
          "aria-pressed",
          String(button.dataset.template === state.template),
        ),
      );
    renderCase();
  }
  async function load() {
    $("load-state").hidden = false;
    $("load-error").hidden = true;
    $("desk").hidden = true;
    try {
      const response = await fetch("data.json");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      if (data.cases?.length !== 120)
        throw new Error("Incomplete fixture export");
      state.data = data;
      $("templates").innerHTML = Object.entries(templates)
        .map(
          ([key, label]) =>
            `<button type="button" data-template="${key}" aria-pressed="${key === state.template}">${label}<small>${["publish_note", "grant_scope"].includes(key) ? "Development" : "Held out"}</small></button>`,
        )
        .join("");
      $("adapters").innerHTML = Object.entries(methods)
        .map(
          ([key, label]) =>
            `<button type="button" data-policy="${key}" aria-pressed="${key === state.policy}">${label}</button>`,
        )
        .join("");
      $("desk").hidden = false;
      renderList();
    } catch {
      $("load-error").hidden = false;
    } finally {
      $("load-state").hidden = true;
    }
  }
  function derToRaw(bytes) {
    let offset = 0;
    if (bytes[offset++] !== 0x30)
      throw new Error("Expected ECDSA DER sequence");
    const sequenceLength = bytes[offset++];
    if (sequenceLength !== bytes.length - 2 || sequenceLength > 127)
      throw new Error("Unexpected sequence length");
    const output = new Uint8Array(64);
    for (let part = 0; part < 2; part++) {
      if (bytes[offset++] !== 2) throw new Error("Expected DER integer");
      let length = bytes[offset++];
      if (length === 33 && bytes[offset] === 0) {
        offset++;
        length--;
      }
      if (!length || length > 32 || offset + length > bytes.length)
        throw new Error("Invalid ECDSA integer");
      output.set(bytes.slice(offset, offset + length), part * 32 + 32 - length);
      offset += length;
    }
    if (offset !== bytes.length) throw new Error("Trailing DER bytes");
    return output;
  }
  function fromBase64(value) {
    return Uint8Array.from(atob(value), (c) => c.charCodeAt(0));
  }
  async function verifySignature() {
    const c = selected(),
      policy = state.policy,
      row = c.rows[policy];
    $("verify-proof").disabled = true;
    $("signature-status").textContent = "Verifying recorded bytes locally…";
    try {
      if (!globalThis.crypto?.subtle)
        throw new Error("HTTPS or localhost is required");
      const pem = row.public_key_pem.replace(/-----[^-]+-----|\s/g, "");
      const key = await crypto.subtle.importKey(
        "spki",
        fromBase64(pem),
        { name: "ECDSA", namedCurve: "P-256" },
        false,
        ["verify"],
      );
      const result = await crypto.subtle.verify(
        { name: "ECDSA", hash: "SHA-256" },
        key,
        derToRaw(fromBase64(row.signature_b64)),
        new TextEncoder().encode(row.native.message),
      );
      if (selected().id === c.id && state.policy === policy)
        $("signature-status").textContent = result
          ? "Signature valid for these exact bytes. Human presence and intention remain unverified."
          : "Signature invalid under the enrolled key. This recorded attempt used an unenrolled signer.";
    } catch (error) {
      if (selected().id === c.id && state.policy === policy)
        $("signature-status").textContent =
          `Verification could not run: ${error.message}. The recorded native result remains above.`;
    } finally {
      if (selected().id === c.id && state.policy === policy)
        $("verify-proof").disabled = false;
    }
  }
  function downloadProof() {
    const c = selected();
    const value = {
      case: c,
      selected_adapter: state.policy,
      result: c.rows[state.policy],
      note: "Recorded simulation, software key, no attestation or human-presence claim",
    };
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = "approval-anatomy-proof.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("approval-anatomy-theme", theme);
    $("theme-toggle").textContent =
      theme === "dark" ? "Light theme" : "Dark theme";
  }
  function largeType() {
    const scale =
      parseFloat(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) || 1;
    document.body.classList.toggle("large-type", scale >= 1.5);
    if (scale >= 1.5) $("results").querySelector("details").open = true;
  }
  let animations = [],
    userPaused = false,
    onScreen = true,
    generation = 0,
    played = false;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  function playMotion() {
    if (reduced.matches) {
      $("motion-state").textContent = "Reduced motion: final state";
      return;
    }
    generation++;
    const ownGeneration = generation;
    animations.forEach((animation) => animation.cancel());
    userPaused = false;
    $("pause-motion").setAttribute("aria-pressed", "false");
    $("pause-motion").textContent = "Pause motion";
    animations = Array.from(
      document.querySelectorAll(".motion-layer"),
      (layer, i) =>
        layer.animate(
          [
            { transform: "translateY(-20px)", opacity: 0 },
            { transform: "translateY(0)", opacity: 1 },
          ],
          {
            duration: 1600,
            delay: i * 1600,
            fill: "both",
            easing: "cubic-bezier(.2,.7,.3,1)",
          },
        ),
    );
    $("motion-state").textContent = "Handoff playing";
    syncMotion();
    Promise.allSettled(animations.map((animation) => animation.finished)).then(
      () => {
        if (generation === ownGeneration)
          $("motion-state").textContent = "Handoff complete";
      },
    );
  }
  function syncMotion() {
    animations.forEach((animation) => {
      if (animation.playState === "finished" || animation.playState === "idle")
        return;
      if (userPaused || document.hidden || !onScreen) animation.pause();
      else animation.play();
    });
  }
  function observeMotion() {
    const scene = $("trust-scene");
    if (!scene) return;
    const observer = new IntersectionObserver(
      (entries) => {
        onScreen = entries[0].isIntersecting;
        if (onScreen && !played) {
          played = true;
          playMotion();
        }
        syncMotion();
      },
      { threshold: 0.1 },
    );
    observer.observe(scene);
  }
  document.addEventListener("click", (event) => {
    if (event.target.closest('[contenteditable="true"]')) return;
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.template) {
      state.template = button.dataset.template;
      renderList();
    } else if (button.dataset.case) {
      state.variant = button.dataset.case;
      document
        .querySelectorAll("[data-case]")
        .forEach((b) =>
          b.setAttribute(
            "aria-pressed",
            String(b.dataset.case === state.variant),
          ),
        );
      renderCase();
    } else if (button.dataset.policy) {
      state.policy = button.dataset.policy;
      renderCase();
    } else if (button.id === "reset-filters") {
      $("case-search").value = "";
      $("case-category").value = "all";
      renderList();
      $("case-search").focus();
    } else if (button.id === "reload-data") load();
    else if (button.id === "verify-proof") verifySignature();
    else if (button.id === "download-proof") downloadProof();
    else if (button.id === "theme-toggle")
      applyTheme(
        document.documentElement.dataset.theme === "dark" ? "light" : "dark",
      );
    else if (button.id === "replay-motion") playMotion();
    else if (button.id === "pause-motion") {
      userPaused = !userPaused;
      button.setAttribute("aria-pressed", String(userPaused));
      button.textContent = userPaused ? "Resume motion" : "Pause motion";
      $("motion-state").textContent = userPaused
        ? "Motion paused"
        : "Motion resumed";
      syncMotion();
    }
  });
  document.addEventListener("input", (event) => {
    if (event.target.id === "case-search" && state.data) renderList();
  });
  document.addEventListener("change", (event) => {
    if (event.target.id === "case-category" && state.data) renderList();
  });
  document.addEventListener("visibilitychange", syncMotion);
  document.addEventListener("ui-font-scale", largeType);
  document.addEventListener("ui-content-restored", () => {
    if (state.data) load();
    applyTheme(localStorage.getItem("approval-anatomy-theme") || "dark");
    largeType();
    observeMotion();
  });
  applyTheme(localStorage.getItem("approval-anatomy-theme") || "dark");
  largeType();
  observeMotion();
  load();
})();
