package com.tops.app;

import android.app.AlarmManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;

import java.util.Calendar;

/** تذكير يومي لطيف الساعة ٦ مساءً، فقط إذا لم يُفتح التطبيق في ذلك اليوم. */
public class Notif extends BroadcastReceiver {
    static final String PREF = "tops", KEY_ON = "notif_on", KEY_DAY = "last_open_day", KEY_LANG = "lang", KEY_MSGS = "notif_msgs", CH = "daily";
    static final String[] MSG = {
            "جدّو ضيّع شي جديد 👴 تساعده يلاقيه؟",
            "هديتك اليومية بانتظارك 🎁 لا تخلّيها تروح!",
            "ماما تسأل: شو بدنا نطبخ اليوم؟ 🍲",
            "دقيقتين بس… اعرف كم عمر عقلك اليوم 🧠",
            "في حدا سبقك بالدوري 😏 رح تسكتله؟",
            "لغز جديد بانتظار المحقّق الذكي 🕵️",
            "الكاسات بانتظارك 🥤 وين العملة؟",
            "مكتبتك مشتاقتلك 📔 اكتب صفحة اليوم",
            "تحدّي اليوم: 10 أسئلة بلا غلط 🔥 بتقدر؟",
            "خمّن العلم قبل ما يخلص الوقت 🌍",
            "توبس عم يستناك 😎 يلا نلعب سوا!",
            "نجمة جديدة ناطرتك ⭐ كمّل سلسلتك"
    };

    static final String[] MSG_EN = {
            "Jiddo lost something again 👴 Can you help him find it?",
            "Your daily gift is waiting 🎁 Don’t miss it!",
            "Mama asks: what shall we cook today? 🍲",
            "Just two minutes… find out your brain age today 🧠",
            "Someone passed you in the league 😏 Will you let that happen?",
            "A new riddle is waiting for a smart detective 🕵️",
            "The cups are waiting 🥤 Where’s the coin?",
            "Your library misses you 📔 Write today’s page",
            "Today’s challenge: 10 questions, no mistakes 🔥 Can you do it?",
            "Guess the flag before time runs out 🌍",
            "Tops is waiting for you 😎 Let’s play!",
            "A new star is waiting for you ⭐ Keep your streak going"
    };
    static final String[] MSG_DE = {
            "Jiddo hat wieder etwas verloren 👴 Hilfst du ihm suchen?",
            "Dein Tagesgeschenk wartet 🎁 Verpass es nicht!",
            "Mama fragt: Was kochen wir heute? 🍲",
            "Nur zwei Minuten… finde dein Gehirnalter von heute heraus 🧠",
            "Jemand hat dich in der Liga überholt 😏 Lässt du dir das gefallen?",
            "Ein neues Rätsel wartet auf dich 🕵️",
            "Die Becher warten 🥤 Wo ist die Münze?",
            "Deine Bibliothek vermisst dich 📔 Schreib die Seite von heute",
            "Aufgabe des Tages: 10 Fragen ohne Fehler 🔥 Schaffst du das?",
            "Errate die Flagge, bevor die Zeit abläuft 🌍",
            "Tops wartet auf dich 😎 Los, wir spielen!",
            "Ein neuer Stern wartet auf dich ⭐ Mach weiter mit deiner Serie"
    };

    /** لغة التطبيق (ترسلها الصفحة: lang:ar / lang:en / lang:de)، والأساس عربي. */
    static String lang(Context c) { return prefs(c).getString(KEY_LANG, "ar"); }
    static String tr(Context c, String ar, String en, String de) {
        String l = lang(c);
        return "de".equals(l) ? de : "en".equals(l) ? en : ar;
    }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences(PREF, Context.MODE_PRIVATE); }
    static int today() { Calendar k = Calendar.getInstance(); return k.get(Calendar.YEAR) * 1000 + k.get(Calendar.DAY_OF_YEAR); }

    static PendingIntent pi(Context c) {
        Intent i = new Intent(c, Notif.class).setAction("com.tops.app.DAILY");
        return PendingIntent.getBroadcast(c, 7, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static void schedule(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        Calendar t = Calendar.getInstance();
        t.set(Calendar.HOUR_OF_DAY, 18); t.set(Calendar.MINUTE, 0); t.set(Calendar.SECOND, 0);
        if (t.getTimeInMillis() <= System.currentTimeMillis()) t.add(Calendar.DAY_OF_YEAR, 1);
        am.setInexactRepeating(AlarmManager.RTC_WAKEUP, t.getTimeInMillis(), AlarmManager.INTERVAL_DAY, pi(c));
    }

    /** إشعار تجربة بعد ١٠ ثواني (من الإعدادات). */
    static void test(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am == null) return;
        Intent i = new Intent(c, Notif.class).setAction("com.tops.app.TEST");
        PendingIntent p = PendingIntent.getBroadcast(c, 9, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        am.set(AlarmManager.RTC_WAKEUP, System.currentTimeMillis() + 10000, p);
    }

    static void cancel(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        if (am != null) am.cancel(pi(c));
    }

    @Override
    public void onReceive(Context c, Intent intent) {
        String a = intent.getAction();
        SharedPreferences p = prefs(c);
        boolean test = "com.tops.app.TEST".equals(a);
        if (!test && !p.getBoolean(KEY_ON, false)) return;
        if (Intent.ACTION_BOOT_COMPLETED.equals(a) || "android.intent.action.MY_PACKAGE_REPLACED".equals(a)) { schedule(c); return; }
        if (!test && p.getInt(KEY_DAY, 0) == today()) return; // لعب اليوم، لا داعي للتذكير
        if (!NotificationManagerCompat.from(c).areNotificationsEnabled()) return;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationManager nm = c.getSystemService(NotificationManager.class);
            if (nm != null) nm.createNotificationChannel(new NotificationChannel(CH, tr(c, "تذكير يومي", "Daily reminder", "Tägliche Erinnerung"), NotificationManager.IMPORTANCE_DEFAULT));
        }
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent op = PendingIntent.getActivity(c, 8, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        String l = lang(c);
        String[] list = "de".equals(l) ? MSG_DE : "en".equals(l) ? MSG_EN : MSG;
        String title = tr(c, "ألغاز توبس", "Tops Quiz", "Tops Quiz");
        try { // نصوص الإشعارات من config.json (notif) إذا موجودة، بلا تحديث للتطبيق
            org.json.JSONObject o = new org.json.JSONObject(p.getString(KEY_MSGS, "{}"));
            title = o.optString("title", title);
            org.json.JSONArray arr = o.optJSONArray("msgs");
            if (arr != null && arr.length() > 0) {
                list = new String[arr.length()];
                for (int i = 0; i < list.length; i++) list[i] = arr.getString(i);
            }
        } catch (org.json.JSONException ignored) { }
        String msg = test ? tr(c, "هيك رح يوصلك التذكير اليومي 🔔", "This is how your daily reminder will look 🔔", "So sieht deine tägliche Erinnerung aus 🔔") : list[(today() % 1000) % list.length];
        NotificationCompat.Builder b = new NotificationCompat.Builder(c, CH)
                .setSmallIcon(R.drawable.ic_notif)
                .setColor(0xFF2F8CF0)
                .setContentTitle(title)
                .setContentText(msg)
                .setContentIntent(op)
                .setAutoCancel(true);
        try { NotificationManagerCompat.from(c).notify(1, b.build()); } catch (SecurityException ignored) { }
    }
}
