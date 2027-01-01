package org.oliom.batteryapp;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.BatteryManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;

public class MainActivity extends Activity {
    private LinearLayout root;
    private TextView percentText, statusText, tempText, voltageText, healthText, powerText;
    private BatteryRing ring;
    private PowerGraph graph;
    private boolean dark = true;
    private int bg, fg;
    private final ArrayList<Float> samples = new ArrayList<>();

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        buildUi();
        Intent sticky = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        if (sticky != null) updateBattery(sticky);
        registerReceiver(batteryReceiver, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
    }

    private final BroadcastReceiver batteryReceiver = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) { updateBattery(i); }
    };

    @Override protected void onDestroy() {
        try { unregisterReceiver(batteryReceiver); } catch (Exception ignored) {}
        super.onDestroy();
    }

    private int dp(float n) { return (int)(n * getResources().getDisplayMetrics().density + 0.5f); }
    private TextView label(String text, int size) {
        TextView v = new TextView(this); v.setText(text); v.setTextSize(size);
        v.setGravity(Gravity.CENTER); return v;
    }
    private void buildUi() {
        bg = dark ? 0xff101018 : 0xfff2f3f7;
        fg = dark ? 0xffffffff : 0xff171722;
        ScrollView scroll = new ScrollView(this);
        root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18),dp(12),dp(18),dp(18)); root.setBackgroundColor(bg);
        scroll.addView(root); setContentView(scroll);

        LinearLayout header = new LinearLayout(this); header.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = label("Battery App",22); title.setGravity(Gravity.CENTER_VERTICAL);
        header.addView(title,new LinearLayout.LayoutParams(0,dp(52),1));
        Button settings = new Button(this); settings.setText("⚙"); header.addView(settings);
        Button about = new Button(this); about.setText("About"); header.addView(about);
        root.addView(header);
        settings.setOnClickListener(v -> new AlertDialog.Builder(this).setTitle("Settings")
            .setItems(new String[]{"Toggle dark mode"}, (d,w) -> { dark=!dark; buildUi(); })
            .setNegativeButton("Close",null).show());
        about.setOnClickListener(v -> new AlertDialog.Builder(this).setTitle("About Battery App")
            .setMessage("Live Android battery information.\nMade for Android.")
            .setPositiveButton("OK",null).show());

        ring = new BatteryRing(this); root.addView(ring,new LinearLayout.LayoutParams(-1,dp(245)));
        percentText = label("--%",36); percentText.setTextColor(fg);
        root.addView(percentText);
        statusText = label("Reading battery…",19); root.addView(statusText);
        tempText = label("Temperature: --",16); root.addView(tempText);
        voltageText = label("Voltage: --",16); root.addView(voltageText);
        healthText = label("Health: --",16); root.addView(healthText);
        powerText = label("Power: --",16); root.addView(powerText);
        root.addView(label("Charging power graph",16));
        graph = new PowerGraph(this); root.addView(graph,new LinearLayout.LayoutParams(-1,dp(115)));
        for (int n=2;n<root.getChildCount();n++) if(root.getChildAt(n) instanceof TextView)
            ((TextView)root.getChildAt(n)).setTextColor(fg);
    }

    private void updateBattery(Intent i) {
        int level=i.getIntExtra("level",-1), scale=i.getIntExtra("scale",100);
        int pct=scale>0 ? Math.max(0,Math.min(100,level*100/scale)) : 0;
        int status=i.getIntExtra("status",-1), plugged=i.getIntExtra("plugged",0);
        int temp=i.getIntExtra("temperature",-1), mv=i.getIntExtra("voltage",-1);
        int health=i.getIntExtra("health",-1);
        String state=status==5 ? "Fully charged" : plugged==0 ? "Discharging" :
            status==2 ? "Charging" : status==4 ? "Connected — not charging" : "Connected";
        percentText.setText(pct+"%");
        statusText.setText(state);
        tempText.setText(temp>=0 ? String.format(java.util.Locale.US,"Temperature: %.1f °C",temp/10.0) : "Temperature: unavailable");
        voltageText.setText(mv>0 ? String.format(java.util.Locale.US,"Voltage: %.2f V",mv/1000.0) : "Voltage: unavailable");
        String[] names={"Unknown","Unknown","Good","Overheat","Dead","Over voltage","Failure","Cold"};
        healthText.setText("Health: "+(health>=0 && health<names.length ? names[health] : "Unknown"));
        int current=0; boolean valid=false;
        try { BatteryManager bm=(BatteryManager)getSystemService(BATTERY_SERVICE);
            current=bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_NOW);
            valid=current!=Integer.MIN_VALUE && mv>0;
        } catch(Exception ignored) {}
        if(valid) {
            float watts=Math.abs(current/1000000f)*(mv/1000f);
            powerText.setText(String.format(java.util.Locale.US,"Power: %.2f W",watts));
            samples.add(watts); if(samples.size()>30) samples.remove(0); graph.invalidate();
        } else powerText.setText("Power: unavailable");
        ring.setPercent(pct);
        percentText.setTextColor(colour(pct));
    }
    private int colour(int p) {
        if(p<=15) return 0xffff3939; if(p<=50) return 0xff3994ff;
        if(p<=84) return 0xffad59ff; return 0xff32d66b;
    }

    private class BatteryRing extends View {
        Paint p=new Paint(3); int value=0;
        BatteryRing(Context c){super(c);}
        void setPercent(int n){value=n;invalidate();}
        @Override protected void onDraw(Canvas c) {
            super.onDraw(c); float x=getWidth()/2f,y=getHeight()/2f,r=Math.min(getWidth(),getHeight())*.37f;
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(11)); p.setStrokeCap(Paint.Cap.ROUND);
            p.setColor(0xff383844); c.drawCircle(x,y,r,p);
            p.setColor(colour(value)); c.drawArc(new RectF(x-r,y-r,x+r,y+r),-90,value*3.6f,false,p);
        }
    }
    private class PowerGraph extends View {
        Paint p=new Paint(3); PowerGraph(Context c){super(c);}
        @Override protected void onDraw(Canvas c) {
            super.onDraw(c); p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(2)); p.setColor(0xff3994ff);
            if(samples.size()<2)return;
            float max=1; for(float f:samples)max=Math.max(max,f);
            for(int n=1;n<samples.size();n++) {
                float x1=(n-1)*getWidth()/(float)(samples.size()-1), x2=n*getWidth()/(float)(samples.size()-1);
                float y1=getHeight()-dp(8)-samples.get(n-1)/max*(getHeight()-dp(16));
                float y2=getHeight()-dp(8)-samples.get(n)/max*(getHeight()-dp(16));
                c.drawLine(x1,y1,x2,y2,p);
            }
        }
    }
}