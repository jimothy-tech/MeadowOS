import QtQuick
import org.kde.notificationmanager as NotificationManager

// Reflect the notification history count only. Reading and dismissal stay in Plasma.
Item {
    readonly property bool unread: history.unreadNotificationsCount + history.activeNotificationsCount > 0
    NotificationManager.Settings { id: settings }
    NotificationManager.Notifications {
        id: history
        showNotifications: true
        showExpired: true
        showDismissed: true
        showJobs: false
        blacklistedDesktopEntries: settings.historyBlacklistedApplications
        blacklistedNotifyRcNames: settings.historyBlacklistedServices
        urgencies: NotificationManager.Notifications.NormalUrgency | NotificationManager.Notifications.CriticalUrgency
                   | (settings.lowPriorityHistory ? NotificationManager.Notifications.LowUrgency : 0)
    }
}
