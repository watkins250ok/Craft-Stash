package com.example.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp

@Preview(widthDp = 108, heightDp = 108, showBackground = true, backgroundColor = 0xFFFFFFFF)
@Composable
fun AppIconPreview() {
    Box(modifier = Modifier.size(108.dp), contentAlignment = Alignment.Center) {
        Canvas(modifier = Modifier.size(72.dp)) {
            val w = size.width
            val h = size.height

            // Minimalist Modern Color Palette
            val pink = Color(0xFFF06292)
            val yellow = Color(0xFFFFD54F)
            val blue = Color(0xFF4FC3F7)
            
            // Box colors
            val boxColor = Color(0xFF8D6E63)
            val boxInside = Color(0xFFD7CCC8)
            val flapColor = Color(0xFFA1887F)

            // 1. Inside of the box
            val insideBox = Path().apply {
                moveTo(w * 0.15f, h * 0.45f)
                lineTo(w * 0.85f, h * 0.45f)
                lineTo(w * 0.7f, h * 0.65f)
                lineTo(w * 0.3f, h * 0.65f)
                close()
            }
            drawPath(insideBox, color = boxInside)

            // 2. The Three Shapes (Spilling out of the box)
            
            // Blue Triangle
            val triangle = Path().apply {
                moveTo(w * 0.35f, h * 0.10f)
                lineTo(w * 0.55f, h * 0.45f)
                lineTo(w * 0.15f, h * 0.45f)
                close()
            }
            drawPath(triangle, color = blue)
            
            // Yellow Square (Rotated slightly)
            val square = Path().apply {
                moveTo(w * 0.35f, h * 0.3f)
                lineTo(w * 0.65f, h * 0.20f)
                lineTo(w * 0.70f, h * 0.45f)
                lineTo(w * 0.45f, h * 0.55f)
                close()
            }
            drawPath(square, color = yellow)

            // Pink Circle
            drawCircle(
                color = pink,
                radius = w * 0.20f,
                center = Offset(w * 0.75f, h * 0.32f)
            )

            // 3. Box Front
            
            // Box Front (overlaps the bottom of the shapes)
            val boxFront = Path().apply {
                moveTo(w * 0.1f, h * 0.45f)
                lineTo(w * 0.9f, h * 0.45f)
                lineTo(w * 0.8f, h * 0.85f)
                lineTo(w * 0.2f, h * 0.85f)
                close()
            }
            drawPath(boxFront, color = boxColor)

            // Label detail on the front of the box
            val labelPath = Path().apply {
                moveTo(w * 0.35f, h * 0.55f)
                lineTo(w * 0.65f, h * 0.55f)
                lineTo(w * 0.6f, h * 0.65f)
                lineTo(w * 0.4f, h * 0.65f)
                close()
            }
            drawPath(labelPath, color = Color(0xFFFAFAFA).copy(alpha = 0.9f))
        }
    }
}
