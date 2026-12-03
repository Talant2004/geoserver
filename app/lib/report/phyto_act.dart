import 'dart:typed_data';

import 'package:flutter/services.dart' show rootBundle;
import 'package:intl/intl.dart';
import 'package:latlong2/latlong.dart';
import 'package:pdf/pdf.dart';
import 'package:pdf/widgets.dart' as pw;

import '../geo.dart';
import '../geoserver_api.dart';
import '../models.dart';

const _black = PdfColors.black;
const _muted = PdfColor.fromInt(0xFF555555);
const _mapWidthPx = 1200;
const _mapHeightPx = 720;

/// Акт фитосанитарного обследования по выбранным очагам повилики.
class PhytoAct {
  PhytoAct({
    required this.survey,
    required this.hotspots,
    this.organization = '',
    DateTime? createdAt,
  }) : createdAt = createdAt ?? DateTime.now();

  final Survey survey;
  final List<Hotspot> hotspots;
  final String organization;
  final DateTime createdAt;

  double get totalAreaHa => hotspots.fold(0.0, (s, h) => s + h.areaHa);
  double get totalAreaM2 => totalAreaHa * 10000;

  String get actNumber =>
      'ФСО-${survey.layerName.hashCode.abs() % 100000}-${DateFormat('yyyyMMdd').format(createdAt)}';

  String get fileBaseName =>
      'akt_${survey.layerName}_${DateFormat('yyyyMMdd_HHmm').format(createdAt)}';
}

Future<Uint8List> buildPhytoActPdf(PhytoAct t, GeoServerApi api) async {
  Future<pw.Font> font(String name) async =>
      pw.Font.ttf(await rootBundle.load('assets/fonts/Roboto-$name.ttf'));
  final theme = pw.ThemeData.withFont(
    base: await font('Regular'),
    bold: await font('Bold'),
    italic: await font('Italic'),
  );

  final allPoints = t.hotspots.expand((h) => h.points).toList();
  final box = MercatorBox.around(allPoints, aspect: _mapHeightPx / _mapWidthPx);
  final image = await api.mapImage(t.survey.layerName, box, _mapWidthPx, _mapHeightPx);
  final fieldCenter = centroid(allPoints);
  final dateFmt = DateFormat('dd.MM.yyyy');
  final placeLine = t.organization.isNotEmpty ? t.organization : '________________';

  final doc = pw.Document(
    title: 'Акт фитосанитарного обследования № ${t.actNumber}',
    creator: 'Повилика',
  );

  doc.addPage(pw.MultiPage(
    pageFormat: PdfPageFormat.a4,
    margin: const pw.EdgeInsets.fromLTRB(48, 40, 48, 40),
    theme: theme,
    build: (ctx) => [
      // Шапка организации (как в бланке акта)
      pw.Center(
        child: pw.Text(
          t.organization.isNotEmpty ? t.organization.toUpperCase() : 'ОРГАНИЗАЦИЯ-ИСПОЛНИТЕЛЬ',
          textAlign: pw.TextAlign.center,
          style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold),
        ),
      ),
      pw.SizedBox(height: 4),
      pw.Center(
        child: pw.Text(
          'АКТ\nфитосанитарного обследования',
          textAlign: pw.TextAlign.center,
          style: const pw.TextStyle(fontSize: 16, fontWeight: pw.FontWeight.bold, lineSpacing: 2),
        ),
      ),
      pw.SizedBox(height: 6),
      pw.Center(
        child: pw.Text('№ ${t.actNumber}', style: const pw.TextStyle(fontSize: 11)),
      ),
      pw.SizedBox(height: 12),
      pw.Row(
        mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
        children: [
          pw.Text('«${dateFmt.format(t.createdAt)}» г.', style: const pw.TextStyle(fontSize: 10)),
          pw.Text(placeLine, style: const pw.TextStyle(fontSize: 10)),
        ],
      ),
      pw.SizedBox(height: 14),
      pw.Text(
        'Настоящий акт составлен по результатам дистанционного фитосанитарного '
        'обследования посевов (насаждений) на наличие карантинного сорного растения '
        '$pestName (повилика полевая) на основе ортофотоплана аэрофотосъёмки БПЛА.',
        style: const pw.TextStyle(fontSize: 10, lineSpacing: 2),
        textAlign: pw.TextAlign.justify,
      ),
      pw.SizedBox(height: 12),
      pw.Text('1. Общие сведения', style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold)),
      pw.SizedBox(height: 6),
      _kvTable([
        ['Хозяйство (землепользователь)', t.survey.farm],
        ['Поле / участок', t.survey.field],
        ['Дата аэрофотосъёмки', dateFmt.format(t.survey.date)],
        ['Дата составления акта', dateFmt.format(t.createdAt)],
        [
          'Координаты центра участка (WGS-84)',
          '${fieldCenter.latitude.toStringAsFixed(6)}° с.ш., ${fieldCenter.longitude.toStringAsFixed(6)}° в.д.',
        ],
        ['Объект выявления', '$pestName (повилика полевая)'],
        ['Количество выявленных очагов', '${t.hotspots.length}'],
      ]),
      pw.SizedBox(height: 14),
      pw.Text(
        '2. Схема расположения очагов на участке',
        style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold),
      ),
      pw.SizedBox(height: 6),
      _map(t, box, image),
      pw.SizedBox(height: 4),
      pw.Text(
        'Рисунок. Ортофотоплан с нанесёнными контурами очагов повилики.',
        style: const pw.TextStyle(fontSize: 8, color: _muted, fontStyle: pw.FontStyle.italic),
      ),
      pw.SizedBox(height: 14),
      pw.Text(
        '3. Сведения о выявленных очагах',
        style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold),
      ),
      pw.SizedBox(height: 6),
      _fociTable(t),
      pw.SizedBox(height: 10),
      pw.Table(
        border: pw.TableBorder.all(color: _black, width: 0.7),
        children: [
          pw.TableRow(children: [
            _cell('Итого очагов', bold: true),
            _cell('${t.hotspots.length}', bold: true, align: pw.Alignment.centerRight),
          ]),
          pw.TableRow(children: [
            _cell('Общая площадь заражения, м²', bold: true),
            _cell(fmtNum(t.totalAreaM2, 1), bold: true, align: pw.Alignment.centerRight),
          ]),
          pw.TableRow(children: [
            _cell('Общая площадь заражения, га', bold: true),
            _cell(fmtNum(t.totalAreaHa, 4), bold: true, align: pw.Alignment.centerRight),
          ]),
        ],
      ),
      pw.SizedBox(height: 14),
      pw.Text('4. Заключение', style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold)),
      pw.SizedBox(height: 6),
      pw.Text(
        'На обследованном участке выявлено ${t.hotspots.length} очаг(ов) повилики полевой '
        'общей площадью ${fmtNum(t.totalAreaM2, 1)} м² (${fmtNum(t.totalAreaHa, 4)} га). '
        'Рекомендуется проведение мероприятий по локализации и ликвидации очагов '
        'в соответствии с действующими фитосанитарными требованиями.',
        style: const pw.TextStyle(fontSize: 10, lineSpacing: 2),
        textAlign: pw.TextAlign.justify,
      ),
      pw.SizedBox(height: 28),
      pw.Text('5. Подписи', style: const pw.TextStyle(fontSize: 11, fontWeight: pw.FontWeight.bold)),
      pw.SizedBox(height: 16),
      _signRow('Представитель организации', '________________ / ________________'),
      pw.SizedBox(height: 14),
      _signRow('Специалист (агроном / фитопатолог)', '________________ / ________________'),
      pw.SizedBox(height: 14),
      _signRow('Представитель хозяйства', '________________ / ________________'),
      pw.SizedBox(height: 20),
      pw.Text('М.П.', style: const pw.TextStyle(fontSize: 10)),
      pw.SizedBox(height: 16),
      pw.Text(
        'Акт составлен в двух экземплярах. Приложение: схема очагов (разд. 2), таблица очагов (разд. 3).',
        style: const pw.TextStyle(fontSize: 8, color: _muted, fontStyle: pw.FontStyle.italic),
      ),
    ],
  ));
  return doc.save();
}

pw.Widget _cell(String text, {bool bold = false, pw.Alignment align = pw.Alignment.centerLeft}) {
  return pw.Padding(
    padding: const pw.EdgeInsets.symmetric(vertical: 5, horizontal: 6),
    child: pw.Align(
      alignment: align,
      child: pw.Text(
        text,
        style: pw.TextStyle(fontSize: 9, fontWeight: bold ? pw.FontWeight.bold : pw.FontWeight.normal),
      ),
    ),
  );
}

pw.Widget _kvTable(List<List<String>> rows) {
  return pw.Table(
    border: pw.TableBorder.all(color: _black, width: 0.6),
    columnWidths: const {0: pw.FlexColumnWidth(1.15), 1: pw.FlexColumnWidth(1.55)},
    children: [
      for (final r in rows)
        pw.TableRow(children: [
          _cell(r[0]),
          _cell(r[1], bold: true),
        ]),
    ],
  );
}

pw.Widget _signRow(String role, String line) {
  return pw.Row(
    crossAxisAlignment: pw.CrossAxisAlignment.end,
    children: [
      pw.Expanded(flex: 3, child: pw.Text(role, style: const pw.TextStyle(fontSize: 10))),
      pw.Expanded(
        flex: 4,
        child: pw.Column(crossAxisAlignment: pw.CrossAxisAlignment.center, children: [
          pw.Text(line, style: const pw.TextStyle(fontSize: 10)),
          pw.SizedBox(height: 2),
          pw.Text('(подпись)                    (ФИО)', style: const pw.TextStyle(fontSize: 7, color: _muted)),
        ]),
      ),
    ],
  );
}

pw.Widget _map(PhytoAct t, MercatorBox box, Uint8List? image) {
  const width = 500.0;
  const height = width * _mapHeightPx / _mapWidthPx;
  return pw.Container(
    decoration: pw.BoxDecoration(border: pw.Border.all(color: _black, width: 0.8)),
    child: pw.CustomPaint(
      size: const PdfPoint(width, height),
      foregroundPainter: (canvas, size) {
        for (final h in t.hotspots) {
          final pts = h.points.map((p) {
            final m = toMercator(p);
            return PdfPoint(
              (m.x - box.minX) / box.width * size.x,
              (m.y - box.minY) / box.height * size.y,
            );
          }).toList();
          void path() {
            canvas.moveTo(pts.first.x, pts.first.y);
            for (final p in pts.skip(1)) {
              canvas.lineTo(p.x, p.y);
            }
            canvas.closePath();
          }

          canvas
            ..saveContext()
            ..setGraphicState(const PdfGraphicState(opacity: 0.35))
            ..setFillColor(PdfColors.red);
          path();
          canvas
            ..fillPath()
            ..restoreContext()
            ..setStrokeColor(PdfColors.red900)
            ..setLineWidth(1.2);
          path();
          canvas.strokePath();
        }
      },
      child: image != null
          ? pw.Image(pw.MemoryImage(image), width: width, height: height, fit: pw.BoxFit.fill)
          : pw.Container(
              width: width,
              height: height,
              color: PdfColors.grey200,
              alignment: pw.Alignment.center,
              child: pw.Text('Схема контуров очагов', style: const pw.TextStyle(fontSize: 9, color: _muted)),
            ),
    ),
  );
}

pw.Widget _fociTable(PhytoAct t) {
  return pw.TableHelper.fromTextArray(
    headers: ['№ п/п', 'Долгота, °', 'Широта, °', 'Площадь очага, м²', 'Площадь, га'],
    data: [
      for (final (i, h) in t.hotspots.indexed)
        () {
          final c = centroid(h.points);
          return [
            '${i + 1}',
            c.longitude.toStringAsFixed(6),
            c.latitude.toStringAsFixed(6),
            fmtNum(h.areaHa * 10000, 1),
            fmtNum(h.areaHa, 4),
          ];
        }(),
    ],
    border: pw.TableBorder.all(color: _black, width: 0.6),
    headerStyle: const pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 8),
    headerDecoration: const pw.BoxDecoration(color: PdfColor.fromInt(0xFFEEEEEE)),
    cellStyle: const pw.TextStyle(fontSize: 8),
    cellAlignments: {
      0: pw.Alignment.center,
      1: pw.Alignment.center,
      2: pw.Alignment.center,
      3: pw.Alignment.centerRight,
      4: pw.Alignment.centerRight,
    },
  );
}
