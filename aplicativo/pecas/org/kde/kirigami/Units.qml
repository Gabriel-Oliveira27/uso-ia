pragma Singleton

import QtQuick

Item {
    id: medidas

    readonly property int gridUnit: Math.max(18, Math.round(letra.height))
    readonly property int smallSpacing: 4
    readonly property int largeSpacing: 8
    readonly property int cornerRadius: 8
    readonly property int longDuration: 200
    readonly property QtObject iconSizes: QtObject {
        readonly property int small: 16
        readonly property int medium: 32
    }

    FontMetrics { id: letra; font: Application.font }
}
