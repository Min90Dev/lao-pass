package app.laopass.offline;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.util.TypedValue;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

/** 홈 화면 복습 위젯: 앱이 넘겨준 진도 카드를 인터넷 없이 보여 줘요. */
public class LaoWidget extends AppWidgetProvider {
    static final String PREFS = "laowidget";
    static final String FLIP = "app.laopass.offline.FLIP";
    static final String NEXT = "app.laopass.offline.NEXT";
    static final long DAY = 86400000L;

    /** 앱 화면이 새 진도 카드를 넘겨줄 때 불러요. */
    static void save(Context c, String json) {
        SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        String oldFirst = first(p.getString("data", null));
        String newFirst = first(json);
        SharedPreferences.Editor e = p.edit().putString("data", json);
        if (newFirst == null || !newFirst.equals(oldFirst)) e.putInt("idx", 0).putBoolean("flip", false);
        e.apply();
        refreshAll(c);
    }

    private static String first(String json) {
        try {
            JSONArray a = new JSONObject(json).getJSONArray("items");
            return a.length() > 0 ? a.getJSONObject(0).optString("lo") + "|" + a.length() : "";
        } catch (Exception e) { return null; }
    }

    static void refreshAll(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, LaoWidget.class));
        for (int id : ids) m.updateAppWidget(id, build(c));
    }

    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, build(c));
    }

    @Override
    public void onReceive(Context c, Intent i) {
        String a = i.getAction();
        if (FLIP.equals(a) || NEXT.equals(a)) {
            SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            int n = count(p.getString("data", null));
            if (n > 0) {
                if (FLIP.equals(a)) {
                    p.edit().putBoolean("flip", !p.getBoolean("flip", false)).apply();
                } else {
                    p.edit().putInt("idx", (p.getInt("idx", 0) + 1) % n).putBoolean("flip", false).apply();
                }
            }
            refreshAll(c);
            return;
        }
        super.onReceive(c, i);
    }

    private static int count(String json) {
        try { return new JSONObject(json).getJSONArray("items").length(); } catch (Exception e) { return 0; }
    }

    private static PendingIntent pi(Context c, String action, int code) {
        Intent i = new Intent(c, LaoWidget.class).setAction(action);
        return PendingIntent.getBroadcast(c, code, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static RemoteViews build(Context c) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        Intent open = new Intent(c, MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent openPi = PendingIntent.getActivity(c, 10, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        v.setOnClickPendingIntent(R.id.head, openPi);

        SharedPreferences p = c.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        JSONObject d = null;
        JSONArray items = null;
        try { d = new JSONObject(p.getString("data", "")); items = d.getJSONArray("items"); } catch (Exception e) { d = null; }

        if (d == null || items == null || items.length() == 0) {
            v.setTextViewText(R.id.stage, "라오어 복습");
            v.setTextViewText(R.id.count, "");
            v.setTextViewText(R.id.lo, "ພາສາລາວ");
            v.setTextViewTextSize(R.id.lo, TypedValue.COMPLEX_UNIT_SP, 30);
            v.setTextViewText(R.id.ro, "phaasaa laao");
            v.setTextViewText(R.id.ko, "앱을 한 번 열면 카드가 나와요");
            v.setTextViewText(R.id.next, "");
            v.setTextViewText(R.id.btnNext, "열기");
            v.setOnClickPendingIntent(R.id.card, openPi);
            v.setOnClickPendingIntent(R.id.btnNext, openPi);
            return v;
        }

        int n = items.length();
        int idx = Math.max(0, Math.min(p.getInt("idx", 0), n - 1));
        boolean flip = p.getBoolean("flip", false);
        JSONObject w = items.optJSONObject(idx);
        if (w == null) w = new JSONObject();

        String stage = d.optString("stage", "") + " 단계 · " + d.optInt("pct", 0) + "%";
        long at = d.optLong("at", 0);
        long days = at > 0 ? (System.currentTimeMillis() - at) / DAY : 0;
        if (days >= 2) stage += " · " + days + "일 전 진도";
        v.setTextViewText(R.id.stage, stage);
        v.setTextViewText(R.id.count, (idx + 1) + "/" + n);

        String lo = w.optString("lo", "");
        v.setTextViewText(R.id.lo, lo);
        v.setTextViewTextSize(R.id.lo, TypedValue.COMPLEX_UNIT_SP, lo.length() <= 6 ? 34 : lo.length() <= 12 ? 28 : 22);
        String tag = w.optString("tag", "");
        if (flip) {
            v.setTextViewText(R.id.ro, w.optString("ro", ""));
            v.setTextViewText(R.id.ko, w.optString("ko", ""));
        } else {
            v.setTextViewText(R.id.ro, tag);
            v.setTextViewText(R.id.ko, "눌러서 뜻 보기");
        }
        int due = d.optInt("due", 0);
        String foot = due > 0 ? "다시 볼 단어 " + due + "개" : "다음: " + d.optString("next", "");
        v.setTextViewText(R.id.next, foot);
        v.setTextViewText(R.id.btnNext, "다음 ›");
        v.setOnClickPendingIntent(R.id.card, pi(c, FLIP, 1));
        v.setOnClickPendingIntent(R.id.btnNext, pi(c, NEXT, 2));
        return v;
    }
}
