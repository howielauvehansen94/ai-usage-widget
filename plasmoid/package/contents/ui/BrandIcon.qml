import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.ksvg as KSvg

Rectangle {
    id: icon
    required property string providerId
    property int iconSize: Kirigami.Units.iconSizes.medium

    implicitWidth: iconSize
    implicitHeight: iconSize
    radius: width / 2
    color: Kirigami.Theme.highlightColor

    KSvg.SvgItem {
        anchors.centerIn: parent
        width: parent.width * 0.58
        height: parent.height * 0.58
        svg: KSvg.Svg {
            imagePath: Qt.resolvedUrl("../assets/" + icon.providerId + ".svg")
        }
    }
}
