(function () {
  "use strict";

  var SEG_COUNT = 14; // 14 segments left (CHARGE) + 14 segments right (ePOWER)
  var leftSegs = [];
  var rightSegs = [];

  var el = {};
  var smoothKw = 0;
  var smoothCons = 14.5;
  var distM = 0;
  var driveSec = 0;
  var lastTime = Date.now();
  var currentEco = 0;       // 0 = Comfort, 1 = ECO PRO, 2 = ECO PRO+
  var currentDsc = "dsc";   // "dsc" | "dtc" | "roller"

  function $(id) { return document.getElementById(id); }

  function buildArc() {
    var g = $("arc-segments");
    if (!g) return;
    var ns = "http://www.w3.org/2000/svg";

    function addSide(isRight) {
      var list = [];
      // Perspective-curved U-arc matching BMW i3 cluster photo
      var cx = 140, cy = 8, rxOut = 128, ryOut = 42, rxIn = 104, ryIn = 30;
      var startDeg = isRight ? 84 : 96;
      var endDeg = isRight ? 18 : 162;
      var step = (endDeg - startDeg) / SEG_COUNT;

      for (var i = 0; i < SEG_COUNT; i++) {
        var a0 = (startDeg + i * step + (isRight ? -0.45 : 0.45)) * Math.PI / 180;
        var a1 = (startDeg + (i + 1) * step - (isRight ? -0.45 : 0.45)) * Math.PI / 180;
        var x1 = cx + rxIn * Math.cos(a0), y1 = cy + ryIn * Math.sin(a0);
        var x2 = cx + rxOut * Math.cos(a0), y2 = cy + ryOut * Math.sin(a0);
        var x3 = cx + rxOut * Math.cos(a1), y3 = cy + ryOut * Math.sin(a1);
        var x4 = cx + rxIn * Math.cos(a1), y4 = cy + ryIn * Math.sin(a1);

        var poly = document.createElementNS(ns, "polygon");
        poly.setAttribute("points",
          x1.toFixed(1) + "," + y1.toFixed(1) + " " +
          x2.toFixed(1) + "," + y2.toFixed(1) + " " +
          x3.toFixed(1) + "," + y3.toFixed(1) + " " +
          x4.toFixed(1) + "," + y4.toFixed(1));
        poly.setAttribute("fill", "url(#arcBgGrad)");
        poly.setAttribute("stroke", "#0c141d");
        poly.setAttribute("stroke-width", "1.1");
        g.appendChild(poly);
        list.push(poly);
      }
      return list;
    }

    leftSegs = addSide(false);
    rightSegs = addSide(true);
  }

  function cacheDom() {
    var ids = [
      "cluster", "cl-speed", "cl-ready", "cl-gear", "cl-mode", "cl-dsc-badge",
      "cl-cons-val", "cl-trip", "cl-odo", "cl-range-val", "cl-batt-icon",
      "soc-fill-0", "soc-fill-1", "soc-fill-2", "soc-fill-3",
      "tt-turn-l", "tt-turn-r", "tt-lights", "tt-highbeam", "tt-dsc", "tt-abs", "tt-pbrake",
      "id-temp", "id-clock", "id-kw", "id-soc-pct", "id-mode-txt",
      "id-cons", "id-avgspd", "id-notif-box", "id-notif-count", "id-notif-msg"
    ];
    for (var i = 0; i < ids.length; i++) {
      el[ids[i]] = $(ids[i]);
    }
  }

  function setOn(node, on) {
    if (!node) return;
    if (on) node.classList.add("on");
    else node.classList.remove("on");
  }

  function formatGear(g) {
    if (g === undefined || g === null) return "P";
    var s = String(g).toUpperCase();
    if (s === "-1" || s === "R") return "R";
    if (s === "0" || s === "N") return "N";
    if (s === "P") return "P";
    return "D";
  }

  function updateArc(kw) {
    var posNorm = Math.max(0, Math.min(1, kw / 125));
    var negNorm = Math.max(0, Math.min(1, -kw / 50));
    var litR = Math.round(posNorm * SEG_COUNT);
    var litL = Math.round(negNorm * SEG_COUNT);

    for (var i = 0; i < SEG_COUNT; i++) {
      rightSegs[i].setAttribute("fill", i < litR ? "url(#arcBlueGrad)" : "url(#arcBgGrad)");
      leftSegs[i].setAttribute("fill", i < litL ? "url(#arcRegenGrad)" : "url(#arcBgGrad)");
    }
  }

  function updateSoc(soc) {
    var pct = Math.max(0, Math.min(100, soc * 100));
    var cls = pct < 10 ? "crit" : (pct < 20 ? "warn" : "");
    if (el["cl-batt-icon"]) {
      el["cl-batt-icon"].className = "cl-batt-icon" + (cls ? " " + cls : "");
    }
    for (var i = 0; i < 4; i++) {
      var fill = el["soc-fill-" + i];
      if (!fill) continue;
      var segPct = Math.max(0, Math.min(1, (pct - i * 25) / 25));
      fill.style.width = (segPct * 100).toFixed(1) + "%";
      fill.className = "soc-fill" + (cls ? " " + cls : "");
    }
    if (el["id-soc-pct"]) el["id-soc-pct"].textContent = Math.round(pct) + "%";
  }

  function renderModeUi() {
    var ecoBadge = el["cl-mode"];
    var dscBadge = el["cl-dsc-badge"];
    var idTxt = el["id-mode-txt"];

    var ecoShort = currentEco === 2 ? "ECO PRO+" : (currentEco === 1 ? "ECO PRO" : "COMFORT");
    var ecoLabel = currentEco === 2 ? "ECO PRO+" : (currentEco === 1 ? "ECO PRO" : "Comfort");
    if (ecoBadge) {
      ecoBadge.textContent = ecoShort;
      ecoBadge.className = "cl-mode-badge" + (currentEco > 0 ? " mode-eco" : "");
    }

    if (dscBadge) {
      if (currentDsc === "dtc") {
        dscBadge.textContent = "DTC";
        dscBadge.className = "cl-dsc-badge mode-dtc";
      } else if (currentDsc === "roller") {
        dscBadge.textContent = "ROLLER";
        dscBadge.className = "cl-dsc-badge mode-off";
      } else {
        dscBadge.textContent = "";
        dscBadge.className = "cl-dsc-badge";
      }
    }

    if (idTxt) {
      var dscSuffix = currentDsc === "dtc" ? " • DTC" : (currentDsc === "roller" ? " • Roller" : "");
      idTxt.textContent = ecoLabel + dscSuffix;
    }
  }

  function setDscMode(modeStr) {
    var m = (modeStr || "dsc").toLowerCase();
    if (m.indexOf("dtc") >= 0) currentDsc = "dtc";
    else if (m.indexOf("off") >= 0 || m.indexOf("roller") >= 0) currentDsc = "roller";
    else currentDsc = "dsc";
    renderModeUi();
  }

  window.setup = function (cfg) {
    // Ready for BeamNG genericGauges setup call
  };

  window.updateMode = function (data) {
    if (data && data.modeName) setDscMode(data.modeName);
  };

  window.updateData = function (data) {
    if (!data) return;
    var e = data.electrics || {};
    var pt = data.powertrain || {};
    var cm = data.customModules || {};

    var now = Date.now();
    var dt = Math.min(0.5, Math.max(0.01, (now - lastTime) / 1000));
    lastTime = now;

    // Speed
    var spdMs = Math.abs(e.wheelspeed || 0);
    var spdKmh = spdMs * 3.6;
    if (el["cl-speed"]) el["cl-speed"].textContent = String(Math.round(spdKmh));

    // Ignition / READY state
    var ign = e.ignitionLevel !== undefined ? e.ignitionLevel : 2;
    var isOn = ign >= 2;
    if (el["cluster"]) el["cluster"].classList.toggle("is-off", !isOn);
    if (el["cl-ready"]) {
      el["cl-ready"].textContent = isOn ? "READY" : "OFF";
      el["cl-ready"].classList.toggle("off", !isOn);
    }

    // Gear
    if (el["cl-gear"]) el["cl-gear"].textContent = formatGear(e.gear);

    // Power (kW) from rearMotor powertrain (exact) or electricMotorData fallback
    var kw = 0;
    if (pt.rearMotor && pt.rearMotor.outputTorque1 !== undefined && pt.rearMotor.outputAV1 !== undefined) {
      kw = (pt.rearMotor.outputTorque1 * pt.rearMotor.outputAV1) / 1000;
    } else if (cm.electricMotorData && cm.electricMotorData.currentPower !== undefined) {
      kw = cm.electricMotorData.currentPower / 1.35962;
    }
    smoothKw += (kw - smoothKw) * 0.35;
    updateArc(smoothKw);
    if (el["id-kw"]) {
      var rKw = Math.round(smoothKw);
      el["id-kw"].textContent = (rKw > 0 ? "+" : "") + rKw + " kW";
    }

    // SOC & Range (37.9 kWh usable -> ~295 km WLTP)
    var soc = e.fuel !== undefined ? e.fuel : 1.0;
    updateSoc(soc);
    var rangeKm = Math.round(soc * 295);
    if (cm.electricMotorData && cm.electricMotorData.remainingRange > 1 && cm.electricMotorData.remainingRange < 1000) {
      rangeKm = Math.round(cm.electricMotorData.remainingRange);
    }
    if (el["cl-range-val"]) el["cl-range-val"].textContent = String(rangeKm);

    // Consumption & average speed
    if (spdKmh > 3) {
      distM += spdMs * dt;
      driveSec += dt;
      var instCons = Math.max(-30, Math.min(99.9, (smoothKw / 0.92) / spdKmh * 100));
      smoothCons += (instCons - smoothCons) * 0.06;
    }
    var consStr = spdKmh > 2 ? Math.max(0, smoothCons).toFixed(1) : "--.-";
    if (el["cl-cons-val"]) el["cl-cons-val"].textContent = consStr;
    if (el["id-cons"]) el["id-cons"].textContent = Math.max(0, smoothCons).toFixed(1);
    var avgKmh = driveSec > 2 ? (distM / driveSec) * 3.6 : spdKmh;
    if (el["id-avgspd"]) el["id-avgspd"].textContent = avgKmh.toFixed(1);

    // Trip & Odometer
    var tripKm = (e.trip || distM) / 1000;
    var odoKm = (e.odometer || 0) / 1000;
    if (el["cl-trip"]) el["cl-trip"].textContent = tripKm.toFixed(1).padStart(5, "0");
    if (el["cl-odo"]) el["cl-odo"].textContent = Math.floor(odoKm).toString().padStart(5, "0");

    // Independent Driving Experience (Comfort / ECO PRO / ECO PRO+) + DSC fallback
    var newEco = e.bmwi3_ecoMode !== undefined ? Math.round(e.bmwi3_ecoMode) : currentEco;
    var modeDirty = false;
    if (newEco !== currentEco) {
      currentEco = newEco;
      modeDirty = true;
    }
    if (e.hasABS === 0 || (e.esc === 0 && e.tcs === 0)) {
      if (currentDsc !== "roller") {
        currentDsc = "roller";
        modeDirty = true;
      }
    }
    if (modeDirty) renderModeUi();

    // Tell-tales
    setOn(el["tt-turn-l"], (e.signal_L || 0) > 0.5);
    setOn(el["tt-turn-r"], (e.signal_R || 0) > 0.5);
    setOn(el["tt-lights"], (e.lights || 0) > 0.5);
    setOn(el["tt-highbeam"], (e.highbeam || 0) > 0.5);
    setOn(el["tt-dsc"], (e.escActive || 0) > 0.5 || (e.tcsActive || 0) > 0.5);
    setOn(el["tt-abs"], (e.absActive || 0) > 0.5 || e.hasABS === 0);
    setOn(el["tt-pbrake"], (e.parkingbrake || 0) > 0.5);

    // Environment temp & clock
    if (cm.environmentData) {
      if (cm.environmentData.temperatureEnv !== undefined && el["id-temp"]) {
        el["id-temp"].textContent = Math.round(cm.environmentData.temperatureEnv) + "°C";
      }
      if (cm.environmentData.time && el["id-clock"]) {
        el["id-clock"].textContent = cm.environmentData.time;
      }
    }

    // Notifications tile
    var alerts = [];
    if ((e.parkingbrake || 0) > 0.5) alerts.push("Parking brake active.");
    if ((e.escActive || 0) > 0.5 || (e.tcsActive || 0) > 0.5) alerts.push("DSC active.");
    if (e.hasABS === 0) alerts.push("DSC & ABS off (Roller).");
    if (soc < 0.15) alerts.push("Low battery charge.");
    if (el["id-notif-count"]) el["id-notif-count"].textContent = String(alerts.length);
    if (el["id-notif-msg"]) el["id-notif-msg"].textContent = alerts.length > 0 ? alerts[0] : "No messages.";
    if (el["id-notif-box"]) el["id-notif-box"].classList.toggle("has-alert", alerts.length > 0);
  };

  buildArc();
  cacheDom();

  // Standalone browser preview fallback
  if (typeof beamng === "undefined") {
    var t = 0;
    setInterval(function () {
      t += 0.15;
      var kw = Math.sin(t) * 90;
      window.updateData({
        electrics: {
          wheelspeed: (55 + Math.sin(t * 0.5) * 35) / 3.6,
          gear: "D",
          fuel: 0.78,
          ignitionLevel: 2,
          trip: 4500 + t * 50,
          odometer: 75353000,
          lights: 1,
          escActive: Math.sin(t) > 0.85 ? 1 : 0,
        },
        powertrain: { rearMotor: { outputTorque1: kw * 2.5, outputAV1: 400 } },
        customModules: { environmentData: { temperatureEnv: 21, time: "15:06" } }
      });
    }, 100);
  }
})();
