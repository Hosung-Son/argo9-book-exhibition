// /go/<isbn> -> Yes24 addon link (env YES24_ADDON_CODE) or fallback to a1bbs.
// The addon code is never stored in this repo or in the public JSON.
const index = require('./books-index.json');

const byIsbn = new Map(Object.entries(index));

module.exports = (req, res) => {
  const isbn = String((req.query && req.query.isbn) || '').replace(/[^0-9Xx]/g, '');
  if (!/^\d{13}$/.test(isbn) || !byIsbn.has(isbn)) {
    res.statusCode = 404;
    res.setHeader('Content-Type', 'text/plain; charset=utf-8');
    res.end('book not found');
    return;
  }
  const productNo = byIsbn.get(isbn) ? String(byIsbn.get(isbn)) : '';
  const addon = process.env.YES24_ADDON_CODE || '';
  let target;
  if (addon && productNo) {
    target = 'https://apis.yes24.com/a/' + encodeURIComponent(addon) +
      '/goods/' + encodeURIComponent(productNo);
  } else {
    target = 'https://a1bbs.com/go/' + isbn;
  }
  res.statusCode = 307;
  res.setHeader('Location', target);
  res.setHeader('Cache-Control', 'no-store');
  res.end();
};
