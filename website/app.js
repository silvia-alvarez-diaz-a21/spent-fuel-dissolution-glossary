(() => {
  const data = JSON.parse(document.getElementById("glossary-data").textContent);
  const terms = data.terms;
  const categories = data.categories;
  const termById = new Map(terms.map((term) => [term.id, term]));
  const categoryById = new Map(categories.map((category) => [category.path, category]));
  const search = document.getElementById("search");
  const results = document.getElementById("results");
  const detail = document.getElementById("detail");
  const categoryList = document.getElementById("category-list");
  const resultsHeading = document.getElementById("results-heading");
  const resultCount = document.getElementById("result-count");
  const visibleCount = document.getElementById("visible-count");
  const total = document.getElementById("total");
  const footerCount = document.getElementById("footer-count");
  const clearSearch = document.getElementById("clear-search");

  let activeCategory = "";
  let selectedId = "";
  const normalize = (value) => String(value ?? "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase();
  const asArray = (value) => Array.isArray(value) ? value : value == null ? [] : [value];
  const categoryFor = (term) => categoryById.get(term.category_path) || categoryById.get(term.category);
  const displayName = (term) => term.term || term.id;

  total.textContent = `${terms.length} terms`;
  footerCount.textContent = `${terms.length} terms · ${categories.length} categories`;

  function renderCategories() {
    categoryList.replaceChildren();
    const allButton = makeCategoryButton("", "All terms", terms.length);
    categoryList.append(allButton);
    for (const category of categories) {
      const count = terms.filter((term) => term.category_path === category.path).length;
      categoryList.append(makeCategoryButton(category.path, category.name, count));
    }
  }

  function makeCategoryButton(path, name, count) {
    const button = document.createElement("button");
    button.className = "category-button";
    button.type = "button";
    button.setAttribute("aria-pressed", String(activeCategory === path));
    const label = document.createElement("span");
    label.textContent = name;
    const number = document.createElement("span");
    number.className = "category-count";
    number.textContent = count;
    button.append(label, number);
    button.addEventListener("click", () => {
      activeCategory = path;
      renderCategories();
      renderResults(true);
    });
    return button;
  }

  function searchText(term) {
    const category = categoryFor(term);
    const synonyms = asArray(term.synonyms).map((synonym) => typeof synonym === "string" ? synonym : synonym.label);
    const related = asArray(term.related_terms).map((relation) => {
      const id = typeof relation === "string" ? relation : relation.id;
      return displayName(termById.get(id) || { id });
    });
    return normalize([
      term.term, term.abbreviation, term.symbol, term.definition, term.description,
      category?.name, category?.description, ...asArray(term.tags), ...synonyms, ...related,
    ].join(" "));
  }

  function matchingTerms() {
    const query = normalize(search.value.trim());
    return terms.filter((term) => {
      const inCategory = !activeCategory || term.category_path === activeCategory;
      return inCategory && (!query || searchText(term).includes(query));
    }).sort((a, b) => displayName(a).localeCompare(displayName(b)));
  }

  function renderResults(selectFirst = false) {
    const matches = matchingTerms();
    const category = categories.find((item) => item.path === activeCategory);
    resultsHeading.textContent = category ? category.name : "All terms";
    visibleCount.textContent = `${matches.length} shown`;
    resultCount.textContent = matches.length === terms.length
      ? `${terms.length} terms`
      : `${matches.length} of ${terms.length} terms`;
    results.replaceChildren();

    if (!matches.length) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "No matching terms.";
      results.append(empty);
      selectedId = "";
      renderDetail(null);
      return;
    }

    if (!matches.some((term) => term.id === selectedId)) {
      selectedId = selectFirst ? matches[0].id : matches[0].id;
    }
    for (const term of matches) results.append(makeResultButton(term));
    renderDetail(termById.get(selectedId));
  }

  function makeResultButton(term) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "result-item";
    button.setAttribute("role", "listitem");
    button.setAttribute("aria-current", String(term.id === selectedId));
    const title = document.createElement("span");
    title.className = "result-title";
    title.textContent = displayName(term);
    const category = document.createElement("span");
    category.className = "result-meta";
    category.textContent = categoryFor(term)?.name || term.category || "";
    const snippet = document.createElement("span");
    snippet.className = "result-snippet";
    snippet.textContent = term.description || term.definition || "";
    button.append(title, category, snippet);
    button.addEventListener("click", () => selectTerm(term.id, true));
    return button;
  }

  function selectTerm(id, updateHash, clearFilters = false) {
    const term = termById.get(id);
    if (!term) return;
    if (clearFilters) {
      activeCategory = "";
      search.value = "";
      renderCategories();
    }
    selectedId = id;
    if (updateHash) history.replaceState(null, "", `#${encodeURIComponent(id)}`);
    renderResults();
  }

  function addSection(parent, label, content) {
    if (content == null || content === "" || (Array.isArray(content) && content.length === 0)) return null;
    const section = document.createElement("section");
    section.className = "detail-section";
    const heading = document.createElement("h3");
    heading.textContent = label;
    section.append(heading);
    if (content instanceof Node) section.append(content);
    else {
      const paragraph = document.createElement("p");
      paragraph.textContent = String(content);
      section.append(paragraph);
    }
    parent.append(section);
    return section;
  }

  function addListSection(parent, label, items, renderItem) {
    const values = asArray(items).filter((item) => item != null && item !== "");
    if (!values.length) return;
    const list = document.createElement("ul");
    for (const item of values) {
      const li = document.createElement("li");
      if (renderItem) renderItem(li, item);
      else li.textContent = String(item);
      list.append(li);
    }
    addSection(parent, label, list);
  }

  function addTags(parent, tags) {
    const values = asArray(tags).filter(Boolean);
    if (!values.length) return;
    const wrap = document.createElement("div");
    wrap.className = "tag-list";
    for (const value of values) {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = value;
      wrap.append(tag);
    }
    parent.append(wrap);
  }

  function addRelatedTerms(parent, related) {
    const groups = new Map();
    for (const entry of asArray(related)) {
      const relation = typeof entry === "string" ? "related-to" : entry.relation || "related-to";
      const id = typeof entry === "string" ? entry : entry.id;
      if (!groups.has(relation)) groups.set(relation, []);
      groups.get(relation).push(id);
    }
    if (!groups.size) return;
    const content = document.createElement("div");
    for (const [relation, ids] of groups) {
      const row = document.createElement("p");
      row.className = "term-link-group";
      const label = document.createElement("strong");
      label.textContent = `${relation}: `;
      row.append(label, "{");
      ids.forEach((id, index) => {
        if (index) row.append(", ");
        const relatedTerm = termById.get(id);
        if (relatedTerm) {
          const link = document.createElement("button");
          link.type = "button";
          link.className = "term-link";
          link.textContent = displayName(relatedTerm);
          link.addEventListener("click", () => selectTerm(id, true, true));
          row.append(link);
        } else {
          row.append(document.createTextNode(id));
        }
      });
      row.append("}");
      content.append(row);
    }
    addSection(parent, "Related terms", content);
  }

  function addReferences(parent, references) {
    const items = asArray(references).filter(Boolean);
    if (!items.length) return;
    const list = document.createElement("ul");
    for (const reference of items) {
      const li = document.createElement("li");
      const citation = reference.citation || reference.id || "Reference";
      const href = reference.url || (reference.doi ? `https://doi.org/${reference.doi}` : "");
      if (href && /^https?:\/\//i.test(href)) {
        const anchor = document.createElement("a");
        anchor.href = href;
        anchor.textContent = citation;
        anchor.target = "_blank";
        anchor.rel = "noopener noreferrer";
        li.append(anchor);
      } else {
        li.append(document.createTextNode(citation));
      }
      if (reference.pages) li.append(document.createTextNode(` (${reference.pages})`));
      if (reference.type) li.append(document.createTextNode(` · ${reference.type}`));
      list.append(li);
    }
    addSection(parent, "References", list);
  }

  function renderDetail(term) {
    detail.replaceChildren();
    if (!term) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "No term selected.";
      detail.append(empty);
      return;
    }

    const category = categoryFor(term);
    const categoryName = document.createElement("p");
    categoryName.className = "detail-category";
    categoryName.textContent = category?.name || term.category || "";
    const title = document.createElement("h2");
    title.className = "detail-title";
    title.textContent = displayName(term);
    if (term.abbreviation) {
      const abbreviation = document.createElement("span");
      abbreviation.className = "abbreviation";
      abbreviation.textContent = ` (${term.abbreviation})`;
      title.append(abbreviation);
    }
    detail.append(categoryName, title);
    if (term.symbol) addSection(detail, "Symbol", term.symbol);
    if (term.description) {
      const description = document.createElement("p");
      description.className = "detail-description";
      description.textContent = term.description;
      detail.append(description);
    }
    if (term.definition) {
      const definition = document.createElement("p");
      definition.className = "detail-definition";
      definition.textContent = term.definition;
      detail.append(definition);
    }
    addTags(detail, term.tags);
    addRelatedTerms(detail, term.related_terms);
    addSection(detail, "Formula", term.formula && (() => {
      const formula = document.createElement("div");
      formula.className = "formula";
      formula.textContent = term.formula;
      return formula;
    })());
    addListSection(detail, "Formula variables", term.formula_variables, (li, variable) => {
      li.textContent = `${variable.symbol || ""}: ${variable.meaning || ""}${variable.unit ? ` (${variable.unit})` : ""}`;
    });
    if (term.units) {
      const units = [];
      if (term.units.si) units.push(`SI: ${term.units.si}`);
      if (term.units.db) units.push(`Database: ${term.units.db}`);
      for (const item of asArray(term.units.other)) {
        units.push(typeof item === "string" ? item : `${item.unit || ""}${item.to_db_unit ? ` (conversion: ${item.to_db_unit})` : ""}`);
      }
      addListSection(detail, "Units", units);
    }
    if (term.typical_range && (term.typical_range.min != null || term.typical_range.max != null)) {
      const range = term.typical_range;
      const bounds = [range.min ?? "", range.max ?? ""].join("–");
      addSection(detail, "Typical range", `${bounds}${range.context ? ` · ${range.context}` : ""}${range.reference ? ` · Reference: ${range.reference}` : ""}`);
    }
    addListSection(detail, "Synonyms", term.synonyms, (li, item) => {
      if (typeof item === "string") li.textContent = item;
      else li.textContent = `${item.label || ""}${item.type ? ` · ${item.type}` : ""}${item.lang ? ` · ${item.lang}` : ""}`;
    });
    if (term.translations && typeof term.translations === "object" && !Array.isArray(term.translations)) {
      addListSection(detail, "Translations", Object.entries(term.translations).map(([language, translation]) => `${language}: ${translation}`));
    }
    addListSection(detail, "Notes", term.notes);
    addListSection(detail, "Pitfalls", term.pitfalls);
    addListSection(detail, "Examples", term.examples, (li, example) => {
      li.textContent = typeof example === "string" ? example : `${example.text || ""}${example.reference ? ` (Reference: ${example.reference})` : ""}`;
    });
    addListSection(detail, "Allowed values", term.allowed_values, (li, value) => {
      li.textContent = typeof value === "string" ? value : `${value.value || ""}${value.definition ? `: ${value.definition}` : ""}`;
    });
    addListSection(detail, "Database mapping", term.db_mapping, (li, mapping) => {
      li.textContent = `${mapping.table || ""}.${mapping.field || ""}${mapping.excel_header ? ` · ${mapping.excel_header}` : ""}${mapping.note ? ` · ${mapping.note}` : ""}`;
    });
    addListSection(detail, "Standards", term.standards);
    addReferences(detail, term.references);
  }

  search.addEventListener("input", () => renderResults(true));
  clearSearch.addEventListener("click", () => {
    search.value = "";
    search.focus();
    renderResults(true);
  });
  window.addEventListener("hashchange", () => {
    const id = decodeURIComponent(window.location.hash.slice(1));
    if (termById.has(id)) selectTerm(id, false, true);
  });

  renderCategories();
  const initialId = decodeURIComponent(window.location.hash.slice(1));
  if (termById.has(initialId)) selectedId = initialId;
  else selectedId = terms[0]?.id || "";
  renderResults();
})();
