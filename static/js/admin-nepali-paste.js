(function () {
  "use strict";

  const converter = window.SamriddhiPreetiUnicode;
  const nepaliFieldSelector = "input[name$='_ne'], textarea[name$='_ne']";

  function announce(field, message) {
    const status = field.parentElement?.querySelector("[data-preeti-status]");
    if (status) status.textContent = message;
  }

  function notifyChange(field) {
    field.dispatchEvent(new Event("input", { bubbles: true }));
    field.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function replaceSelection(field, text) {
    if (typeof field.selectionStart === "number" && typeof field.selectionEnd === "number") {
      field.setRangeText(text, field.selectionStart, field.selectionEnd, "end");
    } else {
      field.value += text;
    }
    notifyChange(field);
  }

  function convertCurrentValue(field) {
    if (!converter) {
      announce(field, "The legacy Preeti converter is unavailable. Reload the page and try again.");
      return;
    }

    const source = field.value;
    if (!source.trim()) {
      announce(field, "Paste legacy Preeti text first.");
      return;
    }
    if (converter.containsDevanagari(source)) {
      announce(field, "This field already contains Unicode Nepali.");
      return;
    }
    const converted = converter.convertPreeti(source);
    if (converted === source) {
      announce(field, "No legacy Preeti characters were found.");
      return;
    }
    field.value = converted;
    notifyChange(field);
    announce(field, "Converted to Unicode Nepali.");
  }

  function enhance(field) {
    if (field.dataset.preetiHelperReady) return;
    field.dataset.preetiHelperReady = "true";
    field.setAttribute("lang", "ne");

    const helper = document.createElement("span");
    helper.className = "preeti-helper";
    helper.innerHTML = '<button type="button" class="button preeti-helper__button">Convert legacy Preeti → Unicode</button><span class="preeti-helper__status" data-preeti-status aria-live="polite"></span>';
    field.insertAdjacentElement("afterend", helper);
    helper.querySelector(".preeti-helper__button").addEventListener("click", () => convertCurrentValue(field));
  }

  document.querySelectorAll(nepaliFieldSelector).forEach(enhance);

  document.addEventListener("focusin", (event) => {
    const field = event.target.closest(nepaliFieldSelector);
    if (field) enhance(field);
  });

  document.addEventListener("paste", (event) => {
    const field = event.target.closest(nepaliFieldSelector);
    const pastedText = event.clipboardData?.getData("text");
    if (!converter || !field || !pastedText || !converter.looksLikePreeti(pastedText)) return;

    event.preventDefault();
    replaceSelection(field, converter.convertPreeti(pastedText));
    announce(field, "Preeti text was converted to Unicode Nepali.");
  });
})();
