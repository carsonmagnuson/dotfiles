// Catppuccin SDDM theme, patched for a 3-monitor desk:
// every screen shows its own slice of the desktop wallpaper (backgrounds/<screen>.png,
// written by sddm-setup.sh from ~/.cache/wall), and only the primary screen gets the
// login box, clock and buttons.
import QtQuick 2.15
import QtQuick.Window 2.15
import QtQuick.Controls 2.15
import "Components"

Item {
  id: root
  height: Screen.height
  width: Screen.width
  // SDDM sets primaryScreen per view; if it's missing, show the panel everywhere
  readonly property bool isPrimary: typeof primaryScreen === "undefined" ? true : primaryScreen

  Rectangle {
    anchors.fill: parent
    z: 0
    color: "#1E2030"
  }
  Image {
    id: backgroundImage
    anchors.fill: parent
    fillMode: Image.PreserveAspectCrop
    z: 1
    source: "backgrounds/" + Screen.name + ".png"
    onStatusChanged: if (status === Image.Error) source = config.Background
    asynchronous: false
    cache: true
    mipmap: true
    clip: true
  }
  // side screens: a light dim so they read as "asleep" next to the login screen
  Rectangle {
    anchors.fill: parent
    z: 2
    color: "#1E2030"
    opacity: root.isPrimary ? 0.0 : 0.35
  }
  Item {
    id: mainPanel
    z: 3
    visible: root.isPrimary
    anchors {
      fill: parent
      margins: 50
    }
    Clock {
      id: time
      visible: config.ClockEnabled == "true" ? true : false
    }
    LoginPanel {
      id: loginPanel
      anchors.fill: parent
    }
  }
  // SDDM opens one window per screen and doesn't activate any of them, so typing went nowhere
  // until you clicked. Activate the login screen's window; the password field already asks for
  // focus inside it (PasswordField.qml: focus: true).
  Timer {
    interval: 300
    running: root.isPrimary
    onTriggered: if (root.Window.window) root.Window.window.requestActivate()
  }
}
