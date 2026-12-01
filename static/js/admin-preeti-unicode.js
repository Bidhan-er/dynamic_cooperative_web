/*
 * Preeti-to-Unicode conversion rules adapted from @nepalibhasha/converter
 * (https://github.com/nepalibhasha/nepali-fonts), licensed under the MIT License.
 *
 * Copyright (c) Nepalibhasha contributors
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions: the above copyright
 * notice and this permission notice shall be included in all copies or
 * substantial portions of the Software.
 */
(function (root) {
  "use strict";

  // Preeti uses ASCII keys as glyph substitutions rather than real Devanagari.
  // This map and the shaping rules below produce standard Unicode Nepali text.
  const CHARACTER_MAP = {
    "0": "ण्", "1": "ज्ञ", "2": "द्द", "3": "घ", "4": "द्ध", "5": "छ",
    "6": "ट", "7": "ठ", "8": "ड", "9": "ढ", "~": "ञ्", "!": "१",
    "@": "२", "#": "३", "$": "४", "%": "५", "^": "६", "&": "७",
    "*": "८", "(": "९", ")": "०", "_": ")", "+": "ं", "\x60": "ञ",
    "-": "(", "=": ".", "Q": "त्त", "W": "ध्", "E": "भ्", "R": "च्",
    "T": "त्", "Y": "थ्", "U": "ग्", "I": "क्ष्", "O": "इ", "P": "ए",
    "}": "ै", "|": "्र", "q": "त्र", "w": "ध", "e": "भ", "r": "च",
    "t": "त", "y": "थ", "u": "ग", "i": "ष्", "o": "य", "p": "उ",
    "[": "ृ", "]": "े", "\\": "्", "A": "ब्", "S": "क्", "D": "म्",
    "F": "ँ", "G": "न्", "H": "ज्", "J": "व्", "K": "प्", "L": "ी",
    ":": "स्", "\"": "ू", "a": "ब", "s": "क", "d": "म", "f": "ा",
    "g": "न", "h": "ज", "j": "व", "k": "प", "l": "ि", ";": "स",
    "'": "ु", "Z": "श्", "X": "ह्", "C": "ऋ", "V": "ख्", "B": "द्य",
    "N": "ल्", "M": "ः", "<": "?", ">": "श्र", "?": "रु", "z": "श",
    "x": "ह", "c": "अ", "v": "ख", "b": "द", "n": "ल", ",": ",",
    ".": "।", "/": "र", "„": "ध्र", "…": "‘", "ˆ": "फ्", "‰": "झ्",
    "‹": "ङ्घ", "‘": "ॅ", "•": "ड्ड", "˜": "ऽ", "›": "द्र", "¡": "ज्ञ्",
    "¢": "द्घ", "£": "घ्", "¤": "झ्", "¥": "र्‍", "§": "ट्ट", "©": "र",
    "ª": "ङ", "«": "्र", "°": "ङ्ढ", "±": "+", "´": "झ", "¶": "ठ्ठ",
    "¿": "रू", "Å": "हृ", "Æ": "”", "Ë": "ङ्ग", "Ì": "न्न", "Í": "ङ्क",
    "Î": "ङ्ख", "Ò": "¨", "Ö": "=", "×": "×", "Ø": "्य", "Ù": ";",
    "Ú": "’", "Û": "!", "Ü": "%", "Ý": "ट्ठ", "ß": "द्म", "å": "द्व",
    "æ": "“", "ç": "ॐ", "÷": "/"
  };

  const POST_RULES = [
    [/्ा/g, ""], [/(त्र|त्त)([^उभप]+?)m/g, "$1m$2"], [/त्रm/g, "क्र"],
    [/त्तm/g, "क्त"], [/([^उभप]+?)m/g, "m$1"], [/उm/g, "ऊ"],
    [/भm/g, "झ"], [/पm/g, "फ"], [/इ\{/g, "ई"], [/ि((.्)*[^्])/g, "$1ि"],
    [/(.[ािीुूृेैोौंःँ]*?)\{/g, "{$1"], [/((.्)*)\{/g, "{$1"], [/\{/g, "र्"],
    [/([ाीुूृेैोौंःँ]+?)(्(.्)*[^्])/g, "$2$1"],
    [/्([ाीुूृेैोौंःँ]+?)((.्)*[^्])/g, "्$2$1"],
    [/([ंँ])([ािीुूृेैोौः]*)/g, "$2$1"], [/ँँ/g, "ँ"], [/ंं/g, "ं"],
    [/ेे/g, "े"], [/ैै/g, "ै"], [/ुु/g, "ु"], [/ूू/g, "ू"], [/^ः/g, ":"],
    [/टृ/g, "ट्ट"], [/ेा/g, "ाे"], [/ैा/g, "ाै"], [/अाे/g, "ओ"],
    [/अाै/g, "औ"], [/अा/g, "आ"], [/एे/g, "ऐ"], [/ाे/g, "ो"], [/ाै/g, "ौ"]
  ];

  function containsDevanagari(text) {
    return /[\u0900-\u097f\ua8e0-\ua8ff]/.test(text || "");
  }

  function looksLikePreeti(text) {
    if (!text || containsDevanagari(text) || !/[A-Za-z]/.test(text)) return false;
    // These markers are uncommon in ordinary prose but common in Preeti text.
    return /[{}\[\]\\|~]/.test(text);
  }

  function convertPreeti(text) {
    if (!text) return "";
    return String(text).split(/(\s+)/).map((token) => {
      if (!token || /^\s+$/.test(token)) return token;
      let mapped = "";
      for (const character of token) mapped += CHARACTER_MAP[character] ?? character;
      for (const [pattern, replacement] of POST_RULES) mapped = mapped.replace(pattern, replacement);
      return mapped;
    }).join("");
  }

  const api = { convertPreeti, containsDevanagari, looksLikePreeti };
  root.SamriddhiPreetiUnicode = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
