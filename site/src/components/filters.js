export function filterValue(q, key, fallback, choices = []) {
  if (!q.has(key)) return fallback;
  const value = q.get(key);
  if (Array.isArray(fallback)) {
    if (value === "") return [];
    const saved = fallback.filter(v => q.getAll(key).includes(v));
    return saved.length ? saved : fallback;
  }
  if (typeof fallback === "boolean") return value === "true" || (value !== "false" && fallback);
  if (typeof fallback === "number") {
    const [min,max,step] = choices;
    const n = Number(value);
    return value.trim() && n >= min && n <= max && (n-min)%step === 0 ? n : fallback;
  }
  return [...choices.values()].includes(value) ? value : fallback;
}

export function setFilter(q, key, value, fallback) {
  q.delete(key);
  if (JSON.stringify(value) === JSON.stringify(fallback)) return;
  if (Array.isArray(value) && value.length) value.forEach(v => q.append(key,v));
  else q.set(key,value);
}

export function saveFilter(key,value,fallback) {
  const url = new URL(location.href);
  setFilter(url.searchParams,key,value,fallback);
  history.replaceState(history.state,"",url);
}

export function controls(Inputs) {
  return function input(key,type,label,choices,value,options={}) {
    const saved = filterValue(new URLSearchParams(location.search),key,value,choices);
    const config = {label,value:saved,...options};
    const form = type === "toggle" ? Inputs.toggle(config) : Inputs[type](type==="range"?choices.slice(0,2):choices,config);
    form.addEventListener("input",()=>saveFilter(key,form.value,value));
    return form;
  };
}
