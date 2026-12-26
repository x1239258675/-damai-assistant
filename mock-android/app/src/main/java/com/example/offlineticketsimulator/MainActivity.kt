package com.example.offlineticketsimulator

import android.app.Activity
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var root: LinearLayout
    private lateinit var status: TextView
    private var retries = 0
    private var paused = false
    private var pending = false
    private val logs = mutableListOf<String>()
    private fun log(s: String) {
        logs.add(s)
        if (logs.size > 50) logs.removeAt(0)
        status.text = "重试次数：$retries / 3\n暂停：$paused  待重试：$pending\n\n" + logs.joinToString("\n")
    }
    private fun button(label: String, action: () -> Unit) {
        root.addView(Button(this).apply {
            text = label
            setOnClickListener { action() }
        })
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 32, 24, 32)
        }
        val scroll = ScrollView(this)
        scroll.addView(root)
        setContentView(scroll)
        root.addView(TextView(this).apply {
            text = "离线模拟器\n仅模拟状态，不连接任何购票平台。"
            textSize = 20f
        })
        status = TextView(this)
        button("重置") { retries = 0; paused = false; pending = false; logs.clear(); log("已重置") }
        button("模拟繁忙提示") {
            if (!paused) {
                if (retries >= 3) { paused = true; pending = false; log("达到重试上限，暂停") }
                else { pending = true; log("繁忙：等待模拟重试") }
            }
        }
        button("推进一次虚拟重试") {
            if (!paused && pending && retries < 3) {
                retries++; pending = false; log("模拟重试 $retries")
            } else log("无可执行的重试")
        }
        button("模拟验证码") { pending = false; paused = true; log("验证码：暂停") }
        button("模拟官方排队") { pending = false; retries = 0; log("排队：取消重试，不刷新") }
        button("模拟加载 / 提示消失") { pending = false; log("取消待重试") }
        button("模拟未知弹窗") { pending = false; paused = true; log("未知弹窗：暂停") }
        button("模拟支付页面") { pending = false; paused = true; log("支付页面：暂停") }
        root.addView(status)
        log("准备就绪")
    }
}
