import base64
from django.core.files.base import ContentFile
from rest_framework import serializers


class SVGStringOrFileField(serializers.FileField):
    def to_internal_value(self, data):
        if isinstance(data, str):
            svg_content = data
            if svg_content.startswith('data:image/svg+xml;'):  # data URI handling
                header, svg_content = svg_content.split(',', 1)
                try:
                    svg_bytes = base64.b64decode(svg_content)
                except Exception as exc:
                    raise serializers.ValidationError('Invalid base64 SVG content.') from exc
                name = 'icon.svg'
                return ContentFile(svg_bytes, name=name)

            if svg_content.strip().startswith('<svg'):
                name = 'icon.svg'
                return ContentFile(svg_content.encode('utf-8'), name=name)

            raise serializers.ValidationError('Icon must be an SVG file upload or SVG XML content.')

        return super().to_internal_value(data)
