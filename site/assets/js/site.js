/* Renewal Solution — progressive enhancement only. All content is server-rendered. */
(function () {
  "use strict";

  var ga4 = window.__RS_GA4__ || "";
  var gtm = window.__RS_GTM__ || "";
  var consentKey = "rs_analytics_consent";
  var banner = document.getElementById("cookie-banner");

  function consent() {
    try { return localStorage.getItem(consentKey); } catch (err) { return null; }
  }

  function loadAnalytics() {
    if (consent() !== "accept") return;
    if (ga4 && !window.__RS_GA4_LOADED__) {
      var s = document.createElement("script");
      s.async = true;
      s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ga4);
      document.head.appendChild(s);
      window.gtag("config", ga4, { anonymize_ip: true });
      window.__RS_GA4_LOADED__ = true;
    }
    if (gtm && !window.__RS_GTM_LOADED__) {
      (function (w, d, l) {
        w[l] = w[l] || [];
        w[l].push({ "gtm.start": Date.now(), event: "gtm.js" });
        var s = d.createElement("script");
        s.async = true;
        s.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(gtm);
        d.head.appendChild(s);
      })(window, document, "dataLayer");
      window.__RS_GTM_LOADED__ = true;
    }
  }

  if (banner && !consent()) {
    banner.hidden = false;
  }

  function navigationToggle() {
    var btn = document.querySelector(".nav-toggle");
    var nav = document.getElementById("main-nav");
    if (!btn || !nav) return;
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a")) {
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      }
    });
  }

  function track(name, el, extra) {
    window.dataLayer = window.dataLayer || [];
    var payload = {
      event: name,
      consent_state: consent() === "accept" ? "granted" : "denied",
      page_path: location.pathname,
      source: el.getAttribute("data-source") || "",
      service: el.getAttribute("data-service") || "",
      area: el.getAttribute("data-area") || ""
    };
    if (extra) {
      Object.keys(extra).forEach(function (k) { payload[k] = extra[k]; });
    }
    window.dataLayer.push(payload);
  }

  document.addEventListener("click", function (ev) {
    var consentBtn = ev.target.closest("[data-consent]");
    if (consentBtn) {
      try { localStorage.setItem(consentKey, consentBtn.getAttribute("data-consent")); } catch (err) { /* storage blocked */ }
      if (banner) banner.hidden = true;
      loadAnalytics();
      return;
    }
    var el = ev.target.closest("[data-event]");
    if (!el) return;
    if (el.getAttribute("aria-disabled") === "true") {
      ev.preventDefault();
      return;
    }
    track(el.getAttribute("data-event"), el);
  });

  function enquiryForm() {
    var form = document.getElementById("enquiry-form");
    if (!form) return;
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var wa = form.getAttribute("data-wa");
      if (!wa || wa === "#contact") {
        var note = document.getElementById("form-status");
        if (note) note.textContent = "Contact details are not configured yet. Please call once the verified number is published.";
        return;
      }
      var value = function (id) {
        var field = document.getElementById(id);
        return field ? field.value.trim() : "";
      };
      var service = value("f-service");
      var area = value("f-area");
      var lines = [
        "Hi " + (window.__RS_BRAND__ || "Renewal Solution") + ", I would like an appliance repair enquiry.",
        "Name: " + value("f-name"),
        "Phone: " + value("f-phone"),
        "Service: " + service,
        "Area: " + area,
        "Appliance brand / model: " + value("f-model"),
        "Fault: " + value("f-issue"),
        "I understand the estimate is given after diagnosis and a written quote is provided on arrival before work starts."
      ];
      track("enquiry_form_submit", form, { service: service, area: area });
      window.location.href = wa.replace("{MESSAGE}", encodeURIComponent(lines.join("\n")));
    });
  }

  navigationToggle();
  enquiryForm();
  loadAnalytics();
})();
