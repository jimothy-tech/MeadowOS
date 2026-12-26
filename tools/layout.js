// Plasma runs this layout once, when it creates a fresh Meadow desktop.
const plasma = getApiVersion(1);
const panel = new Panel();
panel.location = "bottom";
panel.height = Math.round(3 * gridUnit);
const start = panel.addWidget("org.kde.plasma.kickoff");
start.currentConfigGroup = ["Shortcuts"];
start.writeConfig("global", "Alt+F1");
start.currentConfigGroup = ["General"];
start.writeConfig("icon", "meadow-sunflower");
start.writeConfig("showAppsByName", true);
start.writeConfig("label", "Menu");
const tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:meadow-browser.desktop",
    "applications:meadow-mail.desktop",
    "applications:org.kde.discover.desktop",
    "applications:systemsettings.desktop"
]);
panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.meadowos.mailbox");
const clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("showSeconds", false);
panel.addWidget("org.kde.plasma.showdesktop");
const screens = desktopsForActivity(currentActivity());
for (let i = 0; i < screens.length; i++) {
    screens[i].wallpaperPlugin = "org.meadowos.seasons";
    screens[i].currentConfigGroup = ["Wallpaper", "org.meadowos.seasons", "General"];
    screens[i].writeConfig("CalendarCard", true);
}
