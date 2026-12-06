(function () {
  "use strict";

  var grid = document.getElementById("spProductGrid");

  if (!grid || !window.SPApi) return;

  var images = [
    "assets/img/portfolio/modern_streetwear.jpg",
    "assets/img/portfolio/urban_casual_collection.jpg",
    "assets/img/portfolio/kemeja_oversize.jpg",
    "assets/img/portfolio/linen_blazer.jpg"
  ];

  function formatPrice(value) {
    var number = Number(value) || 0;
    return "Rp " + number.toLocaleString("id-ID");
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function cardTemplate(item, index) {
    var id = Number(item.item_id);
    var image = images[index % images.length];
    var category = item.description || "Koleksi STOREPAHALA";
    var name = item.name || "Produk " + id;
    var price = formatPrice(item.price);

    return '' +
      '<div class="col-6 col-lg-3 sp-product">' +
        '<div class="sp-product-link">' +
          '<div class="sp-product-media">' +
            '<img src="' + image + '" alt="' + escapeHtml(name) + '" loading="lazy">' +
            '<span class="sp-product-hover"><i class="bi bi-arrow-up-right"></i></span>' +
          '</div>' +
          '<div class="sp-product-info">' +
            '<span class="sp-product-cat">' + escapeHtml(category) + '</span>' +
            '<h3 class="sp-product-name">' + escapeHtml(name) + '</h3>' +
            '<span class="sp-product-price">' + price + '</span>' +
            '<button type="button" class="btn btn-sm btn-dark sp-product-order sp-order-btn" data-id="' + id + '" data-name="' + escapeHtml(name) + '">Pesan</button>' +
          '</div>' +
        '</div>' +
      '</div>';
  }

  window.SPApi.getItems()
    .then(function (data) {
      if (!data.items || !data.items.length) return;
      grid.innerHTML = data.items.map(cardTemplate).join("");
    })
    .catch(function () {
      console.warn("API tidak tersedia, menampilkan data statis");
    });
})();
