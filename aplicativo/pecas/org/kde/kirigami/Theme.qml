pragma Singleton

import QtQuick

Item {
    readonly property bool escuro: Application.styleHints.colorScheme === Qt.ColorScheme.Dark
                                   || (Application.styleHints.colorScheme === Qt.ColorScheme.Unknown && sistema.window.hslLightness < 0.5)
    readonly property color backgroundColor: escuro ? "#181b22" : "#fafafa"
    readonly property color textColor: escuro ? "#eceef2" : "#22262b"
    readonly property color highlightColor: escuro ? Qt.lighter(sistema.accent, sistema.accent.hslLightness < 0.5 ? 1.35 : 1) : sistema.accent
    readonly property color focusColor: highlightColor
    readonly property color neutralTextColor: escuro ? "#ffa94d" : "#e8590c"
    readonly property color negativeTextColor: escuro ? "#ff5c6c" : "#d6293e"
    readonly property font smallFont: Qt.font({ family: Application.font.family, pixelSize: Math.max(11, Math.round(letra.pixelSize * 0.86)) })

    SystemPalette { id: sistema }
    FontInfo { id: letra; font: Application.font }
}
