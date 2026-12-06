/* 办公宝 · 电脑版前端（Vue 3 全局构建，无打包步骤） */
(function () {
  'use strict';
  var Vue = window.Vue;
  var createApp = Vue.createApp, reactive = Vue.reactive, computed = Vue.computed;

  /* ================= 会话与工具 ================= */
  var SKEY = 'bbble_session', UKEY = 'bbble_uuid';
  function readSession() { try { return JSON.parse(localStorage.getItem(SKEY) || 'null'); } catch (e) { return null; } }
  function getUuid() {
    var u = localStorage.getItem(UKEY);
    if (!u) { u = 'pc-' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36); localStorage.setItem(UKEY, u); }
    return u;
  }
  var UUID = getUuid();

  var ui = reactive({ cartCount: 0, user: readSession(), toastMsg: '', loading: 0, cats: [] });
  function toast(msg) { ui.toastMsg = msg; clearTimeout(toast._t); toast._t = setTimeout(function () { ui.toastMsg = ''; }, 1800); }
  function money(n) { return (Number(n) || 0).toFixed(2); }
  function img(u) {
    if (!u) return '';
    if (/^https?:/i.test(u)) return u.replace(/^http:\/\/127\.0\.0\.1:8888/i, '');
    return u.charAt(0) === '/' ? u : '/' + u;
  }
  function skuImg(sku) { return img((sku && (sku.thumbnail || sku.small || sku.big)) || ''); }

  /* ================= 请求层 ================= */
  var API = '/buyer';
  function qs(obj) {
    var out = [];
    Object.keys(obj || {}).forEach(function (k) {
      var v = obj[k];
      if (v === undefined || v === null || v === '') return;
      out.push(encodeURIComponent(k) + '=' + encodeURIComponent(v));
    });
    return out.join('&');
  }
  function token() { var s = readSession(); return (s && s.accessToken) || ''; }

  function api(path, opt) {
    opt = opt || {};
    var method = (opt.method || 'GET').toUpperCase();
    var query = Object.assign({}, opt.query || {});
    var t = token();
    if (t) {
      var nonce = String(Math.floor(Math.random() * 900000) + 100000);
      var ts = String(Math.floor(Date.now() / 1000));
      query.nonce = nonce; query.timestamp = ts; query.sign = md5(nonce + ts + t);
    }
    var headers = { clientType: 'PC', uuid: UUID };
    if (t) headers.accessToken = t;
    var body;
    if (opt.body !== undefined && opt.body !== null) {
      if (opt.form) { headers['Content-Type'] = 'application/x-www-form-urlencoded'; body = qs(opt.body); }
      else { headers['Content-Type'] = 'application/json'; body = JSON.stringify(opt.body); }
    }
    var url = API + path + (qs(query) ? '?' + qs(query) : '');
    ui.loading++;
    return fetch(url, { method: method, headers: headers, body: body, credentials: 'same-origin' })
      .then(function (r) { return r.json().catch(function () { return { success: false, message: '服务器返回异常' }; }); })
      .then(function (j) {
        if (j.success === false || (j.code && Number(j.code) !== 200)) throw new Error(j.message || '请求失败');
        return j.result;
      })
      .finally(function () { ui.loading = Math.max(0, ui.loading - 1); });
  }

  /* ================= 路由 ================= */
  var route = reactive({ name: 'home', params: {}, query: {}, key: 0 });
  function parseHash() {
    var raw = (location.hash || '').replace(/^#/, '') || '/';
    var idx = raw.indexOf('?');
    var path = idx >= 0 ? raw.slice(0, idx) : raw;
    var query = {};
    if (idx >= 0) raw.slice(idx + 1).split('&').forEach(function (kv) {
      if (!kv) return;
      var p = kv.split('=');
      query[decodeURIComponent(p[0])] = decodeURIComponent(p[1] || '');
    });
    var seg = path.split('/').filter(Boolean);
    var name = 'home';
    if (seg[0] === 'list') name = 'list';
    else if (seg[0] === 'goods') name = 'goods';
    else if (seg[0] === 'cart') name = 'cart';
    else if (seg[0] === 'checkout') name = 'checkout';
    else if (seg[0] === 'login') name = 'login';
    else if (seg[0] === 'member') name = 'member';
    route.name = name; route.params = { id: seg[1] || '' }; route.query = query; route.key++;
  }
  function go(hash) {
    if (location.hash === hash) parseHash(); else location.hash = hash;
    window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', parseHash);

  function requireLogin() {
    if (token()) return true;
    go('#/login?redirect=' + encodeURIComponent(location.hash.replace(/^#/, '') || '/'));
    return false;
  }

  function refreshCart() {
    if (!token()) { ui.cartCount = 0; return; }
    api('/trade/carts/count').then(function (n) { ui.cartCount = Number(n) || 0; }).catch(function () {});
  }

  var catsTask = null;
  function loadCats() {
    if (!catsTask) {
      catsTask = api('/goods/category/get/0').then(function (list) {
        ui.cats = list || []; return ui.cats;
      }).catch(function () { catsTask = null; return []; });
    }
    return catsTask;
  }

  /* ================= 公共方法 ================= */
  var common = {
    methods: {
      money: money,
      img: img,
      skuImg: skuImg,
      specOf: function (s) {
        if (!s) return '标准配置';
        var v = s.specs;
        if (!v) return '标准配置';
        if (typeof v === 'string') {
          var t = v.trim();
          if (!t || t === '{}' || t === '[]' || t === 'null') return '标准配置';
          try { v = JSON.parse(t); } catch (e) { return t; }
        }
        if (typeof v !== 'object' || v === null) return '标准配置';
        var keys = Object.keys(v);
        if (!keys.length) return '标准配置';
        return keys.map(function (k) { return v[k]; }).join(' / ');
      },
      go: go,
      addCart: function (skuId, num) {
        if (!requireLogin()) return;
        api('/trade/carts', { method: 'POST', query: { skuId: skuId, num: num || 1, cartType: 'CART' } })
          .then(function () { toast('已加入购物车'); refreshCart(); })
          .catch(function (e) { toast(e.message || '加入失败'); });
      }
    }
  };

  /* ================= 顶部 / 底部 ================= */
  var SiteHeader = {
    data: function () { return { kw: '', ui: ui }; },
    computed: {
      user: function () { return ui.user; },
      count: function () { return ui.cartCount; },
      cats: function () { return ui.cats; },
      routeName: function () { return route.name; }
    },
    methods: {
      search: function () {
        var k = (this.kw || '').trim();
        go('#/list' + (k ? '?kw=' + encodeURIComponent(k) : ''));
      },
      logout: function () {
        localStorage.removeItem(SKEY); ui.user = null; ui.cartCount = 0;
        toast('已退出登录'); go('#/');
      }
    },
    template: `
<header>
  <div class="topbar"><div class="wrap">
    <span>企业采购热线 400-800-2026 · 工作日 9:00-18:00</span>
    <span class="spacer"></span>
    <template v-if="user">
      <span>你好，{{ user.nickName || user.username }}</span>
      <a href="#/member">我的订单</a>
      <a href="javascript:;" @click="logout">退出</a>
    </template>
    <template v-else>
      <a href="#/login">登录</a>
      <a href="#/login?redirect=/member">注册</a>
    </template>
    <a href="#/cart">购物车</a>
    <span>企业采购 / 对公开票</span>
  </div></div>

  <div class="site-head"><div class="wrap">
    <a class="logo" href="#/">
      <div class="logo-mark">宝</div>
      <div class="logo-text"><b>办公宝</b><span>OFFICE SUPPLY MALL</span></div>
    </a>
    <div class="search">
      <input v-model="kw" @keyup.enter="search" placeholder="搜索打印机、A4 纸、办公桌椅、投影仪…" aria-label="搜索商品">
      <button @click="search">搜索</button>
    </div>
    <a class="head-cart" href="#/cart">
      我的购物车<span class="badge" v-if="count">{{ count }}</span>
    </a>
  </div></div>

  <nav class="mainnav"><div class="wrap">
    <a class="nav-all" href="#/list">全部商品分类</a>
    <a href="#/" :class="{ on: routeName === 'home' }">首页</a>
    <a v-for="c in cats.slice(0, 8)" :key="c.id" :href="'#/list?categoryId=' + c.id">{{ c.name }}</a>
    <span class="spacer"></span>
    <a href="#/member">企业采购服务</a>
  </div></nav>
</header>`
  };

  var SiteFooter = {
    template: `
<footer class="footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <h5>办公宝 · 企业采购一站式</h5>
        <p>打印机复印机、电脑数码、办公电器、网络安防、<br>会议视听、办公家具、文具日用，一站备齐。</p>
        <p>服务时间：周一至周六 9:00 - 18:00</p>
      </div>
      <div><h5>购物指南</h5><p><a href="#/list">全部商品</a></p><p><a href="#/cart">购物车</a></p><p><a href="#/member">我的订单</a></p></div>
      <div><h5>企业服务</h5><p>对公转账 · 增值税专用发票</p><p>批量采购专属报价</p><p>上门安装与售后</p></div>
      <div><h5>联系我们</h5><p>采购热线 400-800-2026</p><p>邮箱 sales@bangongbao.cn</p><p>地址 山东省济南市</p></div>
    </div>
    <div class="copy">© 2026 办公宝商城 · 本站商品与价格信息以实际下单为准</div>
  </div>
</footer>`
  };

  /* ================= 首页 ================= */
  var HomePage = {
    mixins: [common],
    data: function () { return { banners: [], menus: [], floors: [], heroIndex: 0, ready: false }; },
    computed: { cats: function () { return ui.cats; } },
    mounted: function () { this.load(); },
    beforeUnmount: function () { if (this.timer) clearInterval(this.timer); },
    methods: {
      load: function () {
        var self = this;
        api('/other/pageData/getIndex', { query: { clientType: 'H5' } }).then(function (r) {
          var pd = typeof r.pageData === 'string' ? JSON.parse(r.pageData) : r.pageData;
          var mods = (pd && pd.list) || [];
          var floors = [];
          mods.forEach(function (m, i) {
            var o = m.options || {};
            if (m.type === 'carousel') self.banners = o.list || [];
            else if (m.type === 'menu') self.menus = o.list || [];
            else if (m.type === 'title') {
              var head = (o.list || [])[0] || {};
              var next = mods[i + 1];
              if (!next || next.type !== 'goods') return;
              var g = ((next.options || {}).list || [])[0];
              if (!g || !g.titleWay || !g.titleWay.length) return;
              floors.push({
                title: head.title || '精选',
                tabs: g.titleWay.map(function (x) {
                  return { title: x.title, desc: x.desc, categoryId: x.bindCategory && x.bindCategory.id };
                }),
                active: 0, goods: [], busy: false
              });
            }
          });
          self.floors = floors;
          floors.forEach(function (f, i) { self.loadFloor(i); });
          self.timer = setInterval(function () {
            if (self.banners.length) self.heroIndex = (self.heroIndex + 1) % self.banners.length;
          }, 5200);
        }).catch(function (e) { toast(e.message || '首页加载失败'); })
          .finally(function () { self.ready = true; });
      },
      loadFloor: function (idx) {
        var self = this, f = this.floors[idx], tab = f.tabs[f.active];
        if (!tab || !tab.categoryId) return;
        f.busy = true;
        api('/goods/goods/search', { query: { pageNumber: 1, pageSize: 10, categoryId: tab.categoryId } })
          .then(function (r) { f.goods = (r && r.records) || []; })
          .catch(function () { f.goods = []; })
          .finally(function () { f.busy = false; });
      },
      switchTab: function (idx, ti) {
        var f = this.floors[idx];
        if (f.active === ti) return;
        f.active = ti; this.loadFloor(idx);
      },
      heroGo: function (b) {
        if (!b) return;
        if (b.goodsId) go('#/goods/' + b.goodsId);
        else if (b.id) go('#/list?categoryId=' + b.id);
      }
    },
    template: `
<div class="wrap">
  <section class="hero">
    <div class="cat-panel">
      <div class="cat-line" v-for="c in cats" :key="c.id">
        <a :href="'#/list?categoryId=' + c.id">
          <b>{{ c.name }}</b><i>›</i>
        </a>
        <div class="submenu" v-if="c.children && c.children.length">
          <a v-for="s in c.children" :key="s.id" :href="'#/list?categoryId=' + s.id">{{ s.name }}</a>
        </div>
      </div>
    </div>

    <div class="carousel">
      <img v-if="banners.length" :src="img(banners[heroIndex].img)" @click="heroGo(banners[heroIndex])" alt="活动">
      <div class="dots">
        <span v-for="(b, i) in banners" :key="i" :class="{ on: i === heroIndex }" @click="heroIndex = i"></span>
      </div>
    </div>

    <div class="side-col">
      <div class="side-card">
        <h4>企业采购服务</h4>
        <p>对公开票 · 批量议价 · 上门安装</p>
        <p>满 2000 元包邮（偏远地区除外）</p>
        <p>企业客户可申请 30 天账期</p>
        <a class="btn" href="#/member">查看采购流程 ›</a>
      </div>
      <div class="side-card">
        <h4>今日特价</h4>
        <p>A4 黑白激光打印机 ¥899 起</p>
        <p>热销耗材 · 当日发货</p>
        <p>晒单返 20 元采购券</p>
        <a class="btn" href="#/list?categoryId=1010000000000010001">立即选购 ›</a>
      </div>
    </div>
  </section>

  <section class="services">
    <div class="service"><span class="dot">正</span><div><b>正品行货</b><span>厂家授权 · 假一赔十</span></div></div>
    <div class="service"><span class="dot">速</span><div><b>极速发货</b><span>现货商品 24 小时内出库</span></div></div>
    <div class="service"><span class="dot">票</span><div><b>企业开票</b><span>支持增值税专用发票</span></div></div>
    <div class="service"><span class="dot">修</span><div><b>售后无忧</b><span>7 天无理由 · 全国联保</span></div></div>
  </section>

  <section class="floor" v-for="(f, fi) in floors" :key="fi">
    <div class="floor-head">
      <h3>{{ f.title }}</h3>
      <div class="floor-tabs">
        <button v-for="(t, ti) in f.tabs" :key="ti" :class="{ on: f.active === ti }" @click="switchTab(fi, ti)">{{ t.title }}</button>
      </div>
      <a class="more-link" :href="'#/list?categoryId=' + (f.tabs[f.active] || {}).categoryId">查看更多 ›</a>
    </div>
    <div class="goods-grid">
      <a class="gcard" v-for="g in f.goods" :key="g.id" :href="'#/goods/' + g.goodsId">
        <div class="pic"><img :src="img(g.thumbnail || g.small)" :alt="g.goodsName" loading="lazy"></div>
        <div class="nm">{{ g.goodsName }}</div>
        <div class="pr"><b><small>¥</small>{{ money(g.price) }}</b><span>{{ g.sellingPoint || '' }}</span></div>
        <button class="add" type="button" @click.prevent.stop="addCart(g.id, 1)" title="加入购物车">+</button>
      </a>
    </div>
  </section>

  <div v-if="ready && !floors.length" class="empty">首页内容加载中…</div>
</div>`
  };

  /* ================= 商品列表 ================= */
  var ListPage = {
    mixins: [common],
    props: ['params', 'query'],
    data: function () { return { records: [], total: 0, page: 1, size: 20, order: 'default', kw: '', loading: false }; },
    computed: {
      cats: function () { return ui.cats; },
      activeCat: function () { return this.query.categoryId || ''; },
      shown: function () {
        var arr = this.records.slice();
        if (this.order === 'price-asc') arr.sort(function (a, b) { return a.price - b.price; });
        if (this.order === 'price-desc') arr.sort(function (a, b) { return b.price - a.price; });
        return arr;
      },
      pages: function () {
        var n = Math.max(1, Math.ceil(this.total / this.size));
        var out = [], start = Math.max(1, this.page - 2), end = Math.min(n, start + 4);
        start = Math.max(1, end - 4);
        for (var i = start; i <= end; i++) out.push(i);
        return out;
      },
      catName: function () {
        var id = this.activeCat, found = '';
        (ui.cats || []).forEach(function (c) {
          if (c.id === id) found = c.name;
          (c.children || []).forEach(function (s) { if (s.id === id) found = s.name; });
        });
        return found;
      }
    },
    mounted: function () { this.kw = this.query.kw || ''; this.reload(); },
    methods: {
      reload: function () {
        var self = this, q = { pageNumber: this.page, pageSize: this.size };
        if (this.activeCat) q.categoryId = this.activeCat;
        if (this.query.kw) q.goodsName = this.query.kw;
        this.loading = true;
        api('/goods/goods/search', { query: q }).then(function (r) {
          self.records = (r && r.records) || [];
          self.total = (r && r.total) || 0;
        }).catch(function (e) { toast(e.message); }).finally(function () { self.loading = false; });
      },
      turn: function (p) {
        var max = Math.max(1, Math.ceil(this.total / this.size));
        if (p < 1 || p > max) return;
        this.page = p; this.reload(); window.scrollTo(0, 0);
      }
    },
    template: `
<div class="wrap">
  <div class="page-head">
    <div class="crumb">
      <a href="#/">首页</a> / <a href="#/list">全部商品</a>
      <template v-if="catName"> / <b>{{ catName }}</b></template>
      <template v-if="query.kw"> / 搜索「{{ query.kw }}」</template>
      <span v-if="total" class="muted"> · 共 {{ total }} 件</span>
    </div>
    <div class="sortbar">
      <button :class="{ on: order === 'default' }" @click="order = 'default'">综合</button>
      <button :class="{ on: order === 'price-asc' }" @click="order = 'price-asc'">价格 ↑</button>
      <button :class="{ on: order === 'price-desc' }" @click="order = 'price-desc'">价格 ↓</button>
    </div>
  </div>

  <div class="page-body">
    <aside class="filter">
      <h4>全部分类</h4>
      <a href="#/list" :class="{ on: !activeCat }">全部商品</a>
      <template v-for="c in cats" :key="c.id">
        <a :href="'#/list?categoryId=' + c.id" :class="{ on: activeCat === c.id }"><b>{{ c.name }}</b></a>
        <a v-for="s in (c.children || [])" :key="s.id" :href="'#/list?categoryId=' + s.id"
           :class="{ on: activeCat === s.id }" style="padding-left:22px;font-size:12px">{{ s.name }}</a>
      </template>
    </aside>

    <div class="list-panel">
      <div class="goods-grid" v-if="shown.length">
        <a class="gcard" v-for="g in shown" :key="g.id" :href="'#/goods/' + g.goodsId">
          <div class="pic"><img :src="img(g.thumbnail || g.small)" :alt="g.goodsName" loading="lazy"></div>
          <div class="nm">{{ g.goodsName }}</div>
          <div class="pr"><b><small>¥</small>{{ money(g.price) }}</b><span>{{ g.sellingPoint || '' }}</span></div>
          <button class="add" type="button" @click.prevent.stop="addCart(g.id, 1)" title="加入购物车">+</button>
        </a>
      </div>
      <div v-else-if="!loading" class="empty">没有找到相关商品，换个分类或关键词试试。</div>

      <div class="pager" v-if="total > size">
        <button :disabled="page <= 1" @click="turn(page - 1)">上一页</button>
        <button v-for="p in pages" :key="p" :class="{ on: p === page }" @click="turn(p)">{{ p }}</button>
        <button :disabled="page >= pages[pages.length - 1]" @click="turn(page + 1)">下一页</button>
      </div>
    </div>
  </div>
</div>`
  };

  /* ================= 商品详情 ================= */
  var GoodsPage = {
    mixins: [common],
    props: ['params'],
    data: function () { return { g: null, skuId: '', num: 1, tab: 0, mainImg: '', params_: [], loading: true }; },
    computed: {
      sku: function () {
        var self = this, list = (this.g && this.g.skuList) || [];
        for (var i = 0; i < list.length; i++) if (list[i].id === self.skuId) return list[i];
        return list[0] || null;
      },
      price: function () { return (this.sku && this.sku.price) || (this.g && this.g.price) || 0; },
      gallery: function () { return (this.g && this.g.goodsGalleryList) || []; },
      specText: function () { return this.specOf(this.sku); },
      intro: function () { return (this.g && (this.g.intro || this.g.mobileIntro)) || ''; }
    },
    mounted: function () { this.load(); },
    methods: {
      load: function () {
        var self = this;
        api('/goods/goods/get/' + this.params.id).then(function (g) {
          self.g = g;
          var list = g.skuList || [];
          self.skuId = (list[0] && list[0].id) || '';
          self.mainImg = (g.goodsGalleryList && g.goodsGalleryList[0]) || g.thumbnail || '';
          var p = [];
          (g.goodsParamsDTOList || []).forEach(function (group) {
            (group.goodsParamsItemDTOList || group.params || []).forEach(function (it) {
              p.push({ k: it.paramName || it.name, v: it.paramValue || it.value });
            });
          });
          self.params_ = p;
        }).catch(function (e) { toast(e.message); }).finally(function () { self.loading = false; });
      },
      pickSku: function (s) { this.skuId = s.id; if (s.thumbnail || s.small) this.mainImg = s.small || s.thumbnail; },
      step: function (d) {
        var max = (this.sku && this.sku.quantity) || 999;
        var n = this.num + d;
        if (n < 1) n = 1;
        if (n > max) { n = max; toast('已达库存上限'); }
        this.num = n;
      },
      buyNow: function () {
        if (!requireLogin()) return;
        var self = this;
        api('/trade/carts', { method: 'POST', query: { skuId: this.skuId, num: this.num, cartType: 'CART' } })
          .then(function () { refreshCart(); go('#/cart'); })
          .catch(function (e) { toast(e.message); });
      }
    },
    template: `
<div class="wrap" v-if="g">
  <div class="page-head">
    <div class="crumb"><a href="#/">首页</a> / <a href="#/list">全部商品</a> / <span>{{ g.goodsName }}</span></div>
  </div>
  <div class="detail">
    <div class="gallery">
      <div class="main"><img :src="img(mainImg)" :alt="g.goodsName"></div>
      <div class="thumbs" v-if="gallery.length > 1">
        <img v-for="(it, i) in gallery" :key="i" :src="img(it)" :class="{ on: mainImg === it }" @click="mainImg = it">
      </div>
    </div>
    <div class="dinfo">
      <h1>{{ g.goodsName }}</h1>
      <p class="selling">{{ g.sellingPoint || '' }}</p>
      <div class="pricebox">
        <span class="big"><small>¥</small>{{ money(price) }}</span>
        <span class="old" v-if="g.marketEnable"></span>
        <span class="tag">企业采购价</span>
        <span class="tag">对公开票</span>
      </div>
      <div class="meterow">
        <span class="muted">规格</span>
        <template v-if="g.skuList && g.skuList.length > 1">
          <button v-for="s in g.skuList" :key="s.id" class="sku-chip"
                  :class="{ on: skuId === s.id }" @click="pickSku(s)">{{ specOf(s) }}</button>
        </template>
        <span v-else>{{ specText }}</span>
      </div>
      <div class="meterow">
        <span class="muted">数量</span>
        <div class="qty">
          <button @click="step(-1)">−</button>
          <input v-model.number="num" type="number" min="1">
          <button @click="step(1)">+</button>
        </div>
        <span class="muted" v-if="sku">库存 {{ sku.quantity }} 件</span>
      </div>
      <div class="buy-actions">
        <button class="btn-plain" @click="addCart(skuId, num)">加入购物车</button>
        <button class="btn-primary" @click="buyNow">立即购买</button>
      </div>
      <div class="foot-notes">
        <span>✓ 正品保障</span><span>✓ 24 小时发货</span><span>✓ 7 天无理由退换</span><span>✓ 支持对公转账</span>
      </div>
    </div>
  </div>

  <div class="detail-tabs">
    <div class="tab-head">
      <button :class="{ on: tab === 0 }" @click="tab = 0">商品详情</button>
      <button :class="{ on: tab === 1 }" @click="tab = 1">规格参数</button>
      <button :class="{ on: tab === 2 }" @click="tab = 2">售后保障</button>
    </div>
    <div class="tab-body" v-if="tab === 0">
      <div v-if="intro" v-html="intro"></div>
      <p v-else>商家暂未上传图文详情，商品参数请见「规格参数」。</p>
    </div>
    <div class="tab-body" v-else-if="tab === 1">
      <table class="spec-table" v-if="params_.length">
        <tr v-for="(p, i) in params_" :key="i"><td>{{ p.k }}</td><td>{{ p.v }}</td></tr>
      </table>
      <p v-else class="muted">该商品暂未录入规格参数。</p>
    </div>
    <div class="tab-body" v-else>
      <p>· 商品均为正规渠道供货，享受厂家全国联保。</p>
      <p>· 签收后 7 天内，商品未使用且包装完好可申请退换。</p>
      <p>· 企业客户可联系采购顾问开通账期与批量报价。</p>
    </div>
  </div>
</div>
<div class="wrap" v-else-if="loading"><div class="empty">商品加载中…</div></div>
<div class="wrap" v-else><div class="empty">没有找到该商品，<a href="#/list">看看其他商品</a></div></div>`
  };

  /* ================= 购物车 ================= */
  var CartPage = {
    mixins: [common],
    data: function () { return { stores: [], checked: {}, num: {}, loaded: false, busy: false }; },
    computed: {
      loggedIn: function () { return !!token(); },
      items: function () {
        var out = [];
        this.stores.forEach(function (st) {
          (st.skuList || []).forEach(function (it) {
            out.push({ storeId: st.storeId, storeName: st.storeName, it: it, sku: it.goodsSku || {} });
          });
        });
        return out;
      },
      allChecked: function () { return this.items.length > 0 && this.items.every(function (x) { return !!x.it.checked; }); },
      checkedCount: function () { return this.items.filter(function (x) { return x.it.checked; }).length; },
      checkedQty: function () { return this.items.reduce(function (s, x) { return s + (x.it.checked ? Number(x.it.num) || 0 : 0); }, 0); },
      total: function () {
        return this.items.reduce(function (s, x) {
          if (!x.it.checked) return s;
          return s + (Number(x.sku.price) || 0) * (Number(x.it.num) || 0);
        }, 0);
      }
    },
    mounted: function () {
      if (!token()) { this.loaded = true; return; }
      this.load();
    },
    methods: {
      skuIdOf: function (it) { return it.skuId || (it.goodsSku && it.goodsSku.id) || ''; },
      load: function () {
        var self = this;
        api('/trade/carts/all').then(function (r) {
          self.stores = (r && r.cartList) || [];
        }).catch(function (e) { toast(e.message); }).finally(function () { self.loaded = true; });
      },
      toggle: function (it) {
        var self = this, next = !it.checked;
        api('/trade/carts/sku/checked/' + this.skuIdOf(it), { method: 'POST', query: { checked: next } })
          .then(function () { it.checked = next; })
          .catch(function (e) { toast(e.message); });
      },
      toggleAll: function () {
        var self = this, next = !this.allChecked;
        api('/trade/carts/sku/checked', { method: 'POST', query: { checked: next } })
          .then(function () { self.items.forEach(function (x) { x.it.checked = next; }); })
          .catch(function (e) { toast(e.message); });
      },
      changeNum: function (it, delta) {
        var n = (Number(it.num) || 1) + delta;
        if (n < 1) return;
        var self = this;
        api('/trade/carts/sku/num/' + self.skuIdOf(it), { method: 'POST', query: { num: n } })
          .then(function () { it.num = n; refreshCart(); })
          .catch(function (e) { toast(e.message); });
      },
      remove: function (it) {
        var self = this;
        api('/trade/carts/sku/remove', { method: 'DELETE', query: { skuIds: self.skuIdOf(it) } })
          .then(function () { self.load(); refreshCart(); toast('已移出购物车'); })
          .catch(function (e) { toast(e.message); });
      },
      checkout: function () {
        if (!this.checkedCount) { toast('请先勾选要结算的商品'); return; }
        go('#/checkout');
      }
    },
    template: `
<div class="wrap">
  <div class="page-head"><div class="crumb"><a href="#/">首页</a> / 我的购物车</div></div>

  <div v-if="!loggedIn" class="empty">请先 <a href="#/login?redirect=/cart">登录</a> 后查看购物车。</div>

  <template v-else>
    <div class="cart-panel" v-if="items.length">
      <div class="cart-head">
        <span><input type="checkbox" :checked="allChecked" @change="toggleAll"></span>
        <span>商品信息</span><span>单价</span><span>数量</span><span>小计</span><span>操作</span>
      </div>
      <div class="cart-row" v-for="x in items" :key="skuIdOf(x.it)">
        <span><input type="checkbox" :checked="!!x.it.checked" @change="toggle(x.it)"></span>
        <div class="goods">
          <img :src="skuImg(x.sku)" :alt="x.sku.goodsName">
          <div>
            <a :href="'#/goods/' + x.sku.goodsId" class="nm">{{ x.sku.goodsName }}</a>
            <div class="sp">{{ specOf(x.sku) }}</div>
          </div>
        </div>
        <span class="price">¥{{ money(x.sku.price) }}</span>
        <div class="qty" style="height:34px">
          <button style="width:32px" @click="changeNum(x.it, -1)">−</button>
          <input style="width:46px" :value="x.it.num" readonly>
          <button style="width:32px" @click="changeNum(x.it, 1)">+</button>
        </div>
        <span class="price">¥{{ money((Number(x.sku.price) || 0) * (Number(x.it.num) || 0)) }}</span>
        <a class="del" href="javascript:;" @click="remove(x.it)">删除</a>
      </div>
      <div class="cart-foot">
        <label class="muted"><input type="checkbox" :checked="allChecked" @change="toggleAll" style="vertical-align:-2px;margin-right:6px">全选</label>
        <span class="muted">已选 <b style="color:#ff4d2d">{{ checkedQty }}</b> 件</span>
        <span class="sum">合计：<b>¥{{ money(total) }}</b></span>
        <button class="btn-primary" style="height:44px;padding:0 32px" @click="checkout">去结算</button>
      </div>
    </div>
    <div v-else-if="loaded" class="empty">
      购物车还是空的，<a href="#/list">去逛逛 ›</a>
    </div>
    <div v-else class="empty">加载中…</div>
  </template>
</div>`
  };

  /* ================= 结算 ================= */
  var CheckoutPage = {
    mixins: [common],
    data: function () {
      return {
        trade: null, addresses: [], addrId: '', loaded: false, submitting: false,
        form: { name: '', mobile: '', detail: '', province: '', city: '', district: '', isDefault: true },
        provinces: [], cities: [], districts: []
      };
    },
    computed: {
      skus: function () { return (this.trade && this.trade.checkedSkuList) || []; },
      total: function () {
        return this.skus.reduce(function (s, it) {
          var sku = it.goodsSku || it;
          return s + (Number(sku.price) || 0) * (Number(it.num) || 1);
        }, 0);
      },
      addr: function () {
        var self = this;
        for (var i = 0; i < this.addresses.length; i++) if (this.addresses[i].id === self.addrId) return this.addresses[i];
        return null;
      }
    },
    mounted: function () {
      if (!token()) { go('#/login?redirect=/checkout'); return; }
      this.load();
    },
    methods: {
      load: function () {
        var self = this;
        Promise.all([
          api('/trade/carts/checked', { query: { way: 'CART' } }),
          api('/member/address').then(function (r) { return (r && r.records) || []; }).catch(function () { return []; })
        ]).then(function (res) {
          self.trade = res[0] || null;
          self.addresses = res[1] || [];
          var def = self.addresses.filter(function (a) { return a.isDefault; })[0] || self.addresses[0];
          if (def) { self.addrId = def.id; self.useAddress(def); }
          self.loadRegions();
        }).catch(function (e) { toast(e.message); }).finally(function () { self.loaded = true; });
      },
      useAddress: function (a) {
        var self = this;
        api('/trade/carts/shippingAddress', { method: 'GET', query: { shippingAddressId: a.id, way: 'CART' } })
          .then(function () { self.addrId = a.id; })
          .catch(function (e) { toast(e.message); });
      },
      pick: function (a) { var self = this; self.addrId = a.id; self.useAddress(a); },
      loadRegions: function () {
        var self = this;
        api('/common/region/item/0').then(function (list) { self.provinces = list || []; }).catch(function () {});
      },
      onProvince: function () {
        var self = this;
        this.form.city = ''; this.form.district = ''; this.cities = []; this.districts = [];
        if (!this.form.province) return;
        api('/common/region/item/' + this.form.province).then(function (l) { self.cities = l || []; }).catch(function () {});
      },
      onCity: function () {
        var self = this;
        this.form.district = ''; this.districts = [];
        if (!this.form.city) return;
        api('/common/region/item/' + this.form.city).then(function (l) { self.districts = l || []; }).catch(function () {});
      },
      saveAddress: function () {
        var f = this.form;
        if (!f.name || !f.mobile || !f.province || !f.city || !f.detail) { toast('请填写收货人、电话、地区和详细地址'); return; }
        var self = this;
        var pName = (this.provinces.filter(function (x) { return x.id === f.province; })[0] || {}).name || '';
        var cName = (this.cities.filter(function (x) { return x.id === f.city; })[0] || {}).name || '';
        var dName = (this.districts.filter(function (x) { return x.id === f.district; })[0] || {}).name || '';
        var body = {
          name: f.name, mobile: f.mobile, detail: f.detail, isDefault: 1,
          consigneeAddressPath: [pName, cName, dName].filter(Boolean).join(','),
          consigneeAddressIdPath: [f.province, f.city, f.district].filter(Boolean).join(',')
        };
        api('/member/address', { method: 'POST', form: true, body: body }).then(function () {
          toast('收货地址已保存'); self.load();
        }).catch(function (e) { toast(e.message); });
      },
      submit: function () {
        if (!this.addrId) { toast('请先选择收货地址'); return; }
        if (!this.skus.length) { toast('没有可结算的商品'); return; }
        var self = this;
        this.submitting = true;
        api('/trade/carts/create/trade', { method: 'POST', body: { way: 'CART', client: 'PC' } })
          .then(function (trade) {
            toast('下单成功');
            self.trade = null;
            setTimeout(function () { go('#/member'); }, 600);
          })
          .catch(function (e) { toast(e.message); })
          .finally(function () { self.submitting = false; });
      }
    },
    template: `
<div class="wrap">
  <div class="page-head"><div class="crumb"><a href="#/cart">购物车</a> / 确认订单</div></div>
  <div class="checkout" v-if="loaded && skus.length">
    <div>
      <div class="panel">
        <h3>收货地址</h3>
        <div class="addr" v-for="a in addresses" :key="a.id" :class="{ on: addrId === a.id }" @click="pick(a)">
          <b>{{ a.name }}</b><span>{{ a.mobile }}</span>
          <div class="line2">{{ (a.consigneeAddressPath || '').replace(/,/g, ' ') }} {{ a.detail }}</div>
        </div>
        <p v-if="!addresses.length" class="muted">还没有收货地址，请在下面新增一个。</p>

        <div class="addr-form">
          <input v-model="form.name" placeholder="收货人姓名">
          <input v-model="form.mobile" placeholder="手机号">
          <select v-model="form.province" @change="onProvince">
            <option value="">选择省份</option>
            <option v-for="p in provinces" :key="p.id" :value="p.id">{{ p.name }}</option>
          </select>
          <select v-model="form.city" @change="onCity">
            <option value="">选择城市</option>
            <option v-for="c in cities" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
          <select v-model="form.district">
            <option value="">选择区县</option>
            <option v-for="d in districts" :key="d.id" :value="d.id">{{ d.name }}</option>
          </select>
          <input class="full" v-model="form.detail" placeholder="详细地址（街道、门牌号）">
          <div class="full"><button class="btn-plain" style="height:40px;padding:0 26px" @click="saveAddress">保存并使用新地址</button></div>
        </div>
      </div>

      <div class="panel" style="margin-top:14px">
        <h3>商品清单</h3>
        <div class="co-goods" v-for="(it, i) in skus" :key="i">
          <img :src="skuImg(it.goodsSku || it)" alt="">
          <div class="nm">{{ (it.goodsSku || it).goodsName }}</div>
          <div class="num">¥{{ money((it.goodsSku || it).price) }} × {{ it.num }}</div>
        </div>
      </div>
    </div>

    <div class="panel">
      <h3>订单汇总</h3>
      <div class="sum-row"><span>商品件数</span><span>{{ skus.reduce((s, x) => s + Number(x.num || 1), 0) }} 件</span></div>
      <div class="sum-row"><span>商品金额</span><span>¥{{ money(total) }}</span></div>
      <div class="sum-row"><span>运费</span><span>¥0.00</span></div>
      <div class="sum-row total"><span>应付</span><b>¥{{ money(total) }}</b></div>
      <button class="btn-primary" style="width:100%;margin-top:16px" :disabled="submitting" @click="submit">
        {{ submitting ? '提交中…' : '提交订单' }}
      </button>
      <p class="muted" style="font-size:12px;margin-top:10px">企业内部演示环境已开启免支付，提交后订单直接进入待发货。</p>
    </div>
  </div>

  <div v-else-if="loaded" class="empty">没有待结算的商品，先去 <a href="#/cart">购物车</a> 选几件吧。</div>
  <div v-else class="empty">加载中…</div>
</div>`
  };

  /* ================= 登录 ================= */
  var LoginPage = {
    mixins: [common],
    props: ['query'],
    data: function () { return { username: '', password: '', err: '', busy: false }; },
    methods: {
      submit: function () {
        var self = this;
        if (!this.username || !this.password) { this.err = '请输入用户名和密码'; return; }
        this.err = ''; this.busy = true;
        api('/passport/member/userLogin', {
          method: 'POST', form: true,
          body: { username: this.username, password: md5(this.password) }
        }).then(function (r) {
          localStorage.setItem(SKEY, JSON.stringify({
            accessToken: r.accessToken, refreshToken: r.refreshToken,
            username: self.username, nickName: self.username
          }));
          ui.user = readSession();
          refreshCart();
          toast('登录成功');
          var to = self.query.redirect || '/';
          go('#' + (to.charAt(0) === '/' ? to : '/' + to));
        }).catch(function (e) {
          self.err = e.message || '登录失败，请检查用户名和密码';
        }).finally(function () { self.busy = false; });
      }
    },
    template: `
<div class="login-wrap">
  <h2>登录办公宝</h2>
  <p class="tip">企业采购账号登录后可查看订单、管理和结算购物车。</p>
  <div class="field"><label>用户名</label><input v-model="username" @keyup.enter="submit" autocomplete="username" placeholder="请输入用户名"></div>
  <div class="field"><label>密码</label><input v-model="password" type="password" @keyup.enter="submit" autocomplete="current-password" placeholder="请输入密码"></div>
  <div class="err">{{ err }}</div>
  <button class="btn-primary" style="width:100%;margin-top:6px" :disabled="busy" @click="submit">{{ busy ? '登录中…' : '登 录' }}</button>
  <p class="muted" style="font-size:12px;margin-top:16px">演示账号：pctest / PcTest2026</p>
</div>`
  };

  /* ================= 会员中心 ================= */
  var MemberPage = {
    mixins: [common],
    data: function () { return { tab: 'all', orders: [], page: 1, total: 0, loaded: false }; },
    computed: { user: function () { return ui.user; } },
    mounted: function () {
      if (!token()) { go('#/login?redirect=/member'); return; }
      this.load();
    },
    methods: {
      load: function () {
        var self = this;
        api('/order/order', { query: { pageNumber: 1, pageSize: 50 } }).then(function (r) {
          var all = (r && r.records) || [];
          self.total = (r && r.total) || 0;
          self.orders = self.tab === 'all' ? all : all.filter(function (o) { return o.orderStatus === self.tab; });
        }).catch(function (e) { toast(e.message); }).finally(function () { self.loaded = true; });
      },
      switchTab: function (t) { this.tab = t; this.orders = []; this.load(); },
      statusText: function (o) {
        var map = {
          UNPAID: '待付款', PAID: '待发货', UNDELIVERED: '待发货', PART_DELIVERED: '部分发货',
          DELIVERED: '待收货', COMPLETE: '已完成', CANCELLED: '已取消', FAIL: '已失效'
        };
        return map[o.orderStatus] || map[o.deliverStatus] || o.orderStatus || '进行中';
      },
      itemCount: function (o) {
        return (o.orderItems || []).reduce(function (s, it) { return s + (Number(it.num) || 0); }, 0);
      }
    },
    template: `
<div class="wrap">
  <div class="page-head"><div class="crumb"><a href="#/">首页</a> / 会员中心</div></div>
  <div class="member">
    <aside class="side">
      <a href="javascript:;" :class="{ on: tab === 'all' }" @click="switchTab('all')">全部订单</a>
      <a href="javascript:;" :class="{ on: tab === 'UNPAID' }" @click="switchTab('UNPAID')">待付款</a>
      <a href="javascript:;" :class="{ on: tab === 'PAID' }" @click="switchTab('PAID')">待发货</a>
      <a href="javascript:;" :class="{ on: tab === 'DELIVERED' }" @click="switchTab('DELIVERED')">待收货</a>
      <a href="javascript:;" :class="{ on: tab === 'COMPLETE' }" @click="switchTab('COMPLETE')">已完成</a>
      <a href="#/cart">我的购物车</a>
    </aside>
    <div>
      <div class="panel" style="margin-bottom:14px">
        <h3 style="margin:0">你好，{{ user && (user.nickName || user.username) || '采购用户' }}</h3>
        <p class="muted" style="margin:6px 0 0;font-size:13px">共 {{ total }} 笔订单 · 企业采购可联系顾问开通账期</p>
      </div>
      <div class="order-card" v-for="o in orders" :key="o.sn">
        <div class="oh">
          <span>订单号 <b>{{ o.sn }}</b></span>
          <span>下单时间 {{ o.createTime }}</span>
          <span class="order-status">{{ statusText(o) }}</span>
        </div>
        <div class="ob">
          <div class="order-goods">
            <div class="it" v-for="(it, i) in (o.orderItems || []).slice(0, 3)" :key="i">
              <img :src="img(it.image)" alt="">
              <div class="nm">{{ it.name }} <span class="muted">×{{ it.num }}</span></div>
            </div>
          </div>
          <div style="text-align:right">
            <div class="price" style="font-size:18px">¥{{ money(o.flowPrice) }}</div>
            <div class="muted" style="font-size:12px">共 {{ itemCount(o) }} 件</div>
          </div>
        </div>
      </div>
      <div v-if="loaded && !orders.length" class="empty">还没有订单，<a href="#/list">去挑点办公用品 ›</a></div>
      <div v-if="!loaded" class="empty">加载中…</div>
    </div>
  </div>
</div>`
  };

  /* ================= 启动 ================= */
  var app = createApp({
    data: function () { return { route: route, ui: ui }; },
    computed: { view: function () { return route.name + '-page'; } },
    mounted: function () { parseHash(); refreshCart(); loadCats(); },
    template: `
<div>
  <site-header></site-header>
  <component :is="view" :key="route.key" :params="route.params" :query="route.query"></component>
  <site-footer v-if="route.name !== 'login'"></site-footer>
  <div class="loading" v-if="ui.loading"></div>
  <div class="toast" v-if="ui.toastMsg">{{ ui.toastMsg }}</div>
</div>`
  });

  app.component('site-header', SiteHeader);
  app.component('site-footer', SiteFooter);
  app.component('home-page', HomePage);
  app.component('list-page', ListPage);
  app.component('goods-page', GoodsPage);
  app.component('cart-page', CartPage);
  app.component('checkout-page', CheckoutPage);
  app.component('login-page', LoginPage);
  app.component('member-page', MemberPage);

  app.mount('#app');
})();
