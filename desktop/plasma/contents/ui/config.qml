import QtQuick
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: root
    twinFormLayouts: parentLayout
    property alias formLayout: root
    property alias cfg_Season: season.currentIndex
    property alias cfg_Southern: southern.checked
    property alias cfg_Light: light.currentIndex
    property alias cfg_Motion: motion.currentIndex
    property alias cfg_Growth: growth.currentIndex
    property alias cfg_PauseCovered: pause.checked
    property alias cfg_Mailbox: mailbox.checked
    property alias cfg_CalendarCard: calendar.checked

    Controls.ComboBox {
        id: season
        Kirigami.FormData.label: "Season:"
        model: ["Local calendar", "Spring", "Summer", "Autumn", "Winter"]
    }
    Controls.CheckBox {
        id: southern
        enabled: season.currentIndex === 0
        text: "Southern hemisphere"
    }
    Controls.ComboBox {
        id: light
        Kirigami.FormData.label: "Light:"
        model: ["Local clock (day 06:00–19:59)", "Day", "Night"]
    }
    Controls.ComboBox {
        id: motion
        Kirigami.FormData.label: "Animation:"
        model: ["Still", "Eco · 4 fps", "Gentle · 8 fps", "Smooth · 12 fps"]
    }
    Controls.ComboBox {
        id: growth
        Kirigami.FormData.label: "Garden:"
        model: ["Five minutes per harvest", "One day per harvest", "Always ripe"]
    }
    Controls.CheckBox {
        id: pause
        text: "Pause for fullscreen or maximized apps"
    }
    Controls.CheckBox {
        id: mailbox
        text: "Show unread mail indicator by the path"
    }
    Controls.CheckBox {
        id: calendar
        text: "Show pixel clock and season"
    }
}
