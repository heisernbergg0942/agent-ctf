// Recovered from /app/utils/merge.js on the live container (144.217.91.111:3000)
// via the exploit described in ../writeup.md. Not part of the provided handout
// (the handout omits utils/).
//
// Vulnerable: for...in iterates inherited enumerable keys, and the recursion
// dereferences target['__proto__'] (= Object.prototype) for a "__proto__" key,
// turning a user-supplied JSON body into global prototype pollution.
function merge(target, source) {
  for (const key in source) {
    const value = source[key];
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      if (!target[key] || typeof target[key] !== 'object') {
        target[key] = {};
      }
      merge(target[key], value);
    } else {
      target[key] = value;
    }
  }
  return target;
}

module.exports = merge;
