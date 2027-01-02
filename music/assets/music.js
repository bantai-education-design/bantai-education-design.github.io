/* Ban.Tai MUSIC — Interactive Filtering, Search, Live Status & Calendar Export */
(function () {
  "use strict";

  function norm(s) {
    return (s || "").toString().toLowerCase().normalize("NFKC").trim();
  }

  /* 1. Records archive filter & search */
  var recordsRoot = document.querySelector("[data-music-records]");
  if (recordsRoot) {
    var state = { group: "all", division: "all", award: "all", query: "" };
    var searchInput = recordsRoot.querySelector("[data-music-search]");
    var statusEl = recordsRoot.querySelector("[data-music-status]");
    var eventCards = Array.prototype.slice.call(recordsRoot.querySelectorAll("[data-event-card]"));

    function applyRecordsFilter() {
      var q = norm(state.query);
      var compactQ = q.replace(/\s+/g, "");
      var shownEvents = 0;
      var shownRows = 0;

      eventCards.forEach(function (card) {
        var evGroup = card.getAttribute("data-group") || "";
        var groupOk = state.group === "all" || evGroup === state.group;
        if (!groupOk) {
          card.hidden = true;
          return;
        }
        var divBlocks = Array.prototype.slice.call(card.querySelectorAll("[data-div-block]"));
        var cardRows = 0;

        divBlocks.forEach(function (divEl) {
          var divKey = divEl.getAttribute("data-division") || "";
          var divOk = state.division === "all" || divKey === state.division;
          if (!divOk) {
            divEl.hidden = true;
            return;
          }
          var rows = Array.prototype.slice.call(divEl.querySelectorAll("tbody tr"));
          var matchedInDiv = 0;
          rows.forEach(function (tr) {
            var aw = tr.getAttribute("data-award-tier") || "other";
            var awOk = state.award === "all" || aw === state.award;
            var txt = norm(tr.textContent);
            var qOk = !compactQ || txt.indexOf(q) !== -1 || txt.replace(/\s+/g, "").indexOf(compactQ) !== -1;
            var visible = awOk && qOk;
            tr.hidden = !visible;
            if (visible) matchedInDiv++;
          });
          divEl.hidden = matchedInDiv === 0;
          if (matchedInDiv > 0) {
            cardRows += matchedInDiv;
            if (q || state.award !== "all" || state.division !== "all") {
              divEl.open = true;
            }
          }
          var cntBadge = divEl.querySelector("[data-div-count]");
          if (cntBadge) {
            var total = rows.length;
            cntBadge.textContent = matchedInDiv === total ? total + "件" : matchedInDiv + " / " + total + "件";
          }
        });

        card.hidden = cardRows === 0;
        if (cardRows > 0) {
          shownEvents++;
          shownRows += cardRows;
        }
      });

      if (statusEl) {
        statusEl.textContent = "表示中：" + shownEvents + "大会・" + shownRows + "件";
      }
    }

    recordsRoot.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-filter-type]");
      if (btn) {
        var ftype = btn.getAttribute("data-filter-type");
        var fval = btn.getAttribute("data-filter-value");
        state[ftype] = fval;
        var siblings = recordsRoot.querySelectorAll('[data-filter-type="' + ftype + '"]');
        Array.prototype.forEach.call(siblings, function (b) {
          b.classList.toggle("is-active", b === btn);
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        applyRecordsFilter();
        return;
      }
      if (e.target.closest("[data-expand-all]")) {
        recordsRoot.querySelectorAll("[data-div-block]").forEach(function (d) { if (!d.hidden) d.open = true; });
      } else if (e.target.closest("[data-collapse-all]")) {
        recordsRoot.querySelectorAll("[data-div-block]").forEach(function (d) { d.open = false; });
      } else if (e.target.closest("[data-reset-filters]")) {
        state = { group: "all", division: "all", award: "all", query: "" };
        if (searchInput) searchInput.value = "";
        recordsRoot.querySelectorAll("[data-filter-type]").forEach(function (b) {
          var active = b.getAttribute("data-filter-value") === "all";
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        applyRecordsFilter();
      }
    });

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        state.query = searchInput.value;
        applyRecordsFilter();
      });
    }
    applyRecordsFilter();
  }

  /* 2. Calendar & Events interactive filters + live status + .ics export */
  var scheduleRoot = document.querySelector("[data-music-schedule]");
  if (scheduleRoot) {
    var sState = { genre: "all", target: "all", region: "all", fee: "all", query: "" };
    var sSearch = scheduleRoot.querySelector("[data-schedule-search]");
    var sStatus = scheduleRoot.querySelector("[data-schedule-status]");
    var items = Array.prototype.slice.call(scheduleRoot.querySelectorAll("[data-schedule-item]"));

    var todayIso = new Date().toISOString().slice(0, 10);
    items.forEach(function (el) {
      var start = el.getAttribute("data-start") || "";
      var end = el.getAttribute("data-end") || start;
      var badge = el.querySelector("[data-live-status]");
      if (badge && end) {
        if (end < todayIso) {
          el.classList.add("is-ended");
          badge.textContent = "開催終了";
          badge.className = "m-badge m-badge--ended";
        } else if (start && start <= todayIso && todayIso <= end) {
          badge.textContent = "開催中";
          badge.className = "m-badge m-badge--live";
        }
      }
    });

    function applyScheduleFilter() {
      var q = norm(sState.query);
      var compactQ = q.replace(/\s+/g, "");
      var count = 0;
      items.forEach(function (el) {
        var gOk = sState.genre === "all" || (el.getAttribute("data-genre") || "") === sState.genre;
        var tOk = sState.target === "all" || (el.getAttribute("data-targets") || "").indexOf(sState.target) !== -1;
        var rOk = sState.region === "all" || (el.getAttribute("data-region") || "") === sState.region;
        var fOk = sState.fee === "all" || (el.getAttribute("data-fee") || "") === sState.fee;
        var txt = norm(el.textContent);
        var qOk = !compactQ || txt.indexOf(q) !== -1 || txt.replace(/\s+/g, "").indexOf(compactQ) !== -1;
        var show = gOk && tOk && rOk && fOk && qOk;
        el.hidden = !show;
        if (show) count++;
      });
      if (sStatus) {
        sStatus.textContent = "表示中：" + count + "件（全" + items.length + "件）";
      }
    }

    scheduleRoot.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-sfilter-type]");
      if (btn) {
        var ft = btn.getAttribute("data-sfilter-type");
        var fv = btn.getAttribute("data-sfilter-value");
        sState[ft] = fv;
        scheduleRoot.querySelectorAll('[data-sfilter-type="' + ft + '"]').forEach(function (b) {
          b.classList.toggle("is-active", b === btn);
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        applyScheduleFilter();
        return;
      }
      if (e.target.closest("[data-sreset]")) {
        sState = { genre: "all", target: "all", region: "all", fee: "all", query: "" };
        if (sSearch) sSearch.value = "";
        scheduleRoot.querySelectorAll("[data-sfilter-type]").forEach(function (b) {
          var active = b.getAttribute("data-sfilter-value") === "all";
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        applyScheduleFilter();
        return;
      }
      var icsBtn = e.target.closest("[data-ics-download]");
      if (icsBtn) {
        var title = icsBtn.getAttribute("data-title") || "音楽イベント";
        var start = (icsBtn.getAttribute("data-start") || "").replace(/-/g, "");
        var end = (icsBtn.getAttribute("data-end") || start).replace(/-/g, "");
        var loc = icsBtn.getAttribute("data-location") || "";
        var url = icsBtn.getAttribute("data-url") || "";
        if (!start) return;
        var ics = [
          "BEGIN:VCALENDAR",
          "VERSION:2.0",
          "PRODID:-//Ban.Tai Education Design//Ban.Tai MUSIC//JA",
          "BEGIN:VEVENT",
          "DTSTART;VALUE=DATE:" + start,
          "DTEND;VALUE=DATE:" + end,
          "SUMMARY:" + title.replace(/[\r\n,;]/g, " "),
          "LOCATION:" + loc.replace(/[\r\n,;]/g, " "),
          "URL:" + url,
          "END:VEVENT",
          "END:VCALENDAR"
        ].join("\r\n");
        var blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = (icsBtn.getAttribute("data-id") || "music-event") + ".ics";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(a.href);
      }
    });

    if (sSearch) {
      sSearch.addEventListener("input", function () {
        sState.query = sSearch.value;
        applyScheduleFilter();
      });
    }
    applyScheduleFilter();
  }
})();
