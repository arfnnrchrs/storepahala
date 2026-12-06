(function () {
  "use strict";

  var API_URL = window.SP_API_URL || "http://127.0.0.1:8000";
  var TOKEN_KEY = "sp_token";
  var LOGIN_PAGE = "login.html";

  function getToken() {
    return localStorage.getItem(TOKEN_KEY);
  }

  function setToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
  }

  function clearToken() {
    localStorage.removeItem(TOKEN_KEY);
  }

  function isLoggedIn() {
    return !!getToken();
  }

  function redirectToLogin() {
    if (window.location.pathname.indexOf(LOGIN_PAGE) === -1) {
      window.location.href = LOGIN_PAGE;
    }
  }

  function requireLogin() {
    if (!isLoggedIn()) {
      redirectToLogin();
      return false;
    }
    return true;
  }

  function formatDetail(detail, status) {
    if (typeof detail === "string" && detail) return detail;
    if (Array.isArray(detail) && detail.length) {
      return detail.map(function (entry) {
        if (entry && entry.msg) {
          var field = Array.isArray(entry.loc) ? entry.loc[entry.loc.length - 1] : "";
          return field ? field + ": " + entry.msg : entry.msg;
        }
        return String(entry);
      }).join("; ");
    }
    if (detail && typeof detail === "object") return JSON.stringify(detail);
    return "Request gagal (" + status + ")";
  }

  function apiError(message, status, data) {
    var error = new Error(message);
    error.status = status;
    error.data = data;
    return error;
  }

  function request(path, options) {
    options = options || {};
    var headers = options.headers || {};
    var body = options.body;

    if (body !== undefined && body !== null) {
      headers["Content-Type"] = "application/json";
    }

    var token = getToken();
    if (token && options.auth !== false) {
      headers["Authorization"] = "Bearer " + token;
    }

    return fetch(API_URL + path, {
      method: options.method || "GET",
      headers: headers,
      body: body !== undefined && body !== null ? JSON.stringify(body) : undefined
    }).catch(function () {
      throw apiError("Tidak dapat terhubung ke server. Pastikan backend FastAPI berjalan.", 0, null);
    }).then(function (response) {
      if (response.status === 401 && options.auth !== false) {
        clearToken();
        redirectToLogin();
        throw apiError("Sesi berakhir, silakan login kembali", 401, null);
      }

      return response.json().catch(function () {
        return {};
      }).then(function (data) {
        if (!response.ok) {
          var message = formatDetail(data.detail, response.status);
          if (response.status === 403) message = "Akses ditolak. Anda tidak memiliki izin.";
          if (response.status === 404) message = message || "Data tidak ditemukan.";
          if (response.status === 409) message = message || "Data sudah ada. Silakan muat ulang.";
          if (response.status >= 500) message = "Server error. Silakan coba lagi.";
          throw apiError(message, response.status, data);
        }
        return data;
      });
    });
  }

  function login(username, password) {
    return request("/login", {
      method: "POST",
      auth: false,
      body: { username: username, password: password }
    }).then(function (data) {
      if (!data.access_token) {
        throw apiError("Server tidak mengembalikan access token", 500, data);
      }
      setToken(data.access_token);
      return data;
    });
  }

  function logout() {
    clearToken();
  }

  function getMe() {
    return request("/me");
  }

  function getHealth() {
    return request("/", { auth: false });
  }

  function requireSession() {
    if (!isLoggedIn()) {
      redirectToLogin();
      return Promise.resolve(null);
    }
    return getMe().catch(function () {
      redirectToLogin();
      return null;
    });
  }

  window.SPApi = {
    API_URL: API_URL,
    TOKEN_KEY: TOKEN_KEY,
    getToken: getToken,
    setToken: setToken,
    clearToken: clearToken,
    logout: logout,
    isLoggedIn: isLoggedIn,
    requireLogin: requireLogin,
    requireSession: requireSession,
    request: request,
    login: login,
    getMe: getMe,
    getHealth: getHealth,

    getItems: function () {
      return request("/items");
    },
    getItem: function (id) {
      return request("/items/" + encodeURIComponent(id));
    },
    createItem: function (id, item) {
      return request("/items/" + encodeURIComponent(id), {
        method: "POST",
        body: item
      });
    },
    updateItem: function (id, item) {
      return request("/items/" + encodeURIComponent(id), {
        method: "PUT",
        body: item
      });
    },
    deleteItem: function (id) {
      return request("/items/" + encodeURIComponent(id), {
        method: "DELETE"
      });
    },

    getProductOrders: function () {
      return request("/orders/products");
    },
    getProductOrder: function (id) {
      return request("/orders/products/" + encodeURIComponent(id));
    },
    createProductOrder: function (order) {
      return request("/orders/products", {
        method: "POST",
        body: order
      });
    },
    updateProductOrder: function (id, order) {
      return request("/orders/products/" + encodeURIComponent(id), {
        method: "PUT",
        body: order
      });
    },
    deleteProductOrder: function (id) {
      return request("/orders/products/" + encodeURIComponent(id), {
        method: "DELETE"
      });
    },

    getServiceOrders: function () {
      return request("/orders/services");
    },
    getServiceOrder: function (id) {
      return request("/orders/services/" + encodeURIComponent(id));
    },
    createServiceOrder: function (order) {
      return request("/orders/services", {
        method: "POST",
        body: order
      });
    },
    updateServiceOrder: function (id, order) {
      return request("/orders/services/" + encodeURIComponent(id), {
        method: "PUT",
        body: order
      });
    },
    deleteServiceOrder: function (id) {
      return request("/orders/services/" + encodeURIComponent(id), {
        method: "DELETE"
      });
    }
  };
})();
