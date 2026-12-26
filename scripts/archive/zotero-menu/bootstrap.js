var menuID;

function selected(items) {
  if (items.length !== 1) return null;
  const item = items[0];
  return item.libraryID === Zotero.Libraries.userLibraryID &&
    item.isRegularItem() && item.getField("url") ? item : null;
}

function startup({ id }) {
  menuID = Zotero.MenuManager.registerMenu({
    menuID: "ggame-copy-footnote",
    pluginID: id,
    target: "main/library/item",
    menus: [{
      menuType: "menuitem",
      onShowing(event, context) {
        context.menuElem.setAttribute("label", "复制 ggame 脚注");
        context.setEnabled(!!selected(context.items));
      },
      async onCommand(event, context) {
        const item = selected(context.items);
        if (!item) return;
        try {
          await Zotero.Utilities.Internal.exec("__LAUNCHER__", [item.key, "--copy", "--zotero-only"]);
        } catch (error) {
          Zotero.logError(error);
          Zotero.getMainWindow().alert("复制失败。请检查本机 Zotero API 和 ggame-footnote 命令。");
        }
      }
    }]
  });
}

function shutdown() {
  if (menuID) Zotero.MenuManager.unregisterMenu(menuID);
}

function install() {}
function uninstall() {}
