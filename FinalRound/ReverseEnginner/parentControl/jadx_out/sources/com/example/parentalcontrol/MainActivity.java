package com.example.parentalcontrol;

import android.R;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.View;
import android.view.animation.TranslateAnimation;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/* JADX INFO: loaded from: classes.dex */
public class MainActivity extends Activity {
    private static final int COLOR_ACCENT = -16524603;
    private static final int COLOR_BG_LIGHT = -657931;
    private static final int COLOR_DIVIDER = -2039584;
    private static final int COLOR_PRIMARY = -10354450;
    private static final int COLOR_PRIMARY_DARK = -13172557;
    private static final int COLOR_STATUS_BLOCKED = -2937041;
    private static final int COLOR_SUCCESS = -11751600;
    private static final int COLOR_TEXT_PRIMARY = -14606047;
    private static final int COLOR_TEXT_SECONDARY = -9079435;
    private static final int COLOR_WARNING = -26624;
    private LinearLayout bypassResultCard;
    private View bypassScreen;
    private View dashboardScreen;
    private TextView dotDisplay;
    private View lockScreen;
    private TextView progressText;
    private TextView resultText;
    private EditText urlInput;
    private final StringBuilder pinBuffer = new StringBuilder(6);
    private final View[] progressDots = new View[5];
    private final boolean[] foundUrls = new boolean[5];
    private int foundUrlCount = 0;

    public static native int nativeCheckPin(String str);

    public static native int nativeEmergencyBypass(String str);

    static {
        System.loadLibrary("parental");
    }

    @Override // android.app.Activity
    protected void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        linearLayout.setBackgroundColor(-1);
        this.lockScreen = buildLockScreen();
        this.bypassScreen = buildBypassScreen();
        this.dashboardScreen = buildDashboardScreen();
        linearLayout.addView(this.lockScreen);
        linearLayout.addView(this.bypassScreen);
        linearLayout.addView(this.dashboardScreen);
        this.bypassScreen.setVisibility(8);
        this.dashboardScreen.setVisibility(8);
        setContentView(linearLayout);
    }

    private View buildLockScreen() {
        ScrollView scrollView = new ScrollView(this);
        int i = -1;
        scrollView.setLayoutParams(new LinearLayout.LayoutParams(-1, -1));
        scrollView.setBackgroundColor(-1);
        scrollView.setFillViewport(true);
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        int i2 = -2;
        linearLayout.setLayoutParams(new LinearLayout.LayoutParams(-1, -2));
        linearLayout.addView(makeBanner());
        int i3 = 0;
        linearLayout.addView(spacer(0, 24));
        LockView lockView = new LockView(this);
        lockView.setLayoutParams(new LinearLayout.LayoutParams(dp(120), dp(120)));
        LinearLayout linearLayout2 = new LinearLayout(this);
        linearLayout2.setOrientation(0);
        linearLayout2.setGravity(1);
        linearLayout2.addView(lockView);
        linearLayout.addView(linearLayout2);
        TextView textView = new TextView(this);
        textView.setText("System Lock");
        textView.setTextSize(24.0f);
        textView.setTypeface(Typeface.DEFAULT_BOLD);
        textView.setTextColor(COLOR_TEXT_PRIMARY);
        textView.setGravity(17);
        textView.setPadding(0, 16, 0, 4);
        linearLayout.addView(textView);
        TextView textView2 = new TextView(this);
        textView2.setText("Device access restricted");
        textView2.setTextSize(14.0f);
        textView2.setTextColor(COLOR_TEXT_SECONDARY);
        textView2.setGravity(17);
        textView2.setPadding(0, 0, 0, 32);
        linearLayout.addView(textView2);
        LinearLayout linearLayout3 = new LinearLayout(this);
        linearLayout3.setOrientation(0);
        linearLayout3.setGravity(1);
        TextView textView3 = new TextView(this);
        this.dotDisplay = textView3;
        textView3.setTextSize(32.0f);
        this.dotDisplay.setTextColor(COLOR_PRIMARY);
        this.dotDisplay.setTypeface(Typeface.MONOSPACE);
        updateDotDisplay();
        linearLayout3.addView(this.dotDisplay);
        linearLayout.addView(linearLayout3);
        linearLayout.addView(spacer(0, 24));
        String[][] strArr = {new String[]{"1", "2", "3"}, new String[]{"4", "5", "6"}, new String[]{"7", "8", "9"}, new String[]{"", "0", "BS"}};
        LinearLayout linearLayout4 = new LinearLayout(this);
        linearLayout4.setOrientation(1);
        linearLayout4.setPadding(dp(32), 0, dp(32), 0);
        linearLayout4.setLayoutParams(new LinearLayout.LayoutParams(-1, -2));
        int i4 = 0;
        for (int i5 = 4; i4 < i5; i5 = 4) {
            String[] strArr2 = strArr[i4];
            LinearLayout linearLayout5 = new LinearLayout(this);
            linearLayout5.setOrientation(i3);
            linearLayout5.setLayoutParams(new LinearLayout.LayoutParams(i, i2));
            int length = strArr2.length;
            int i6 = 0;
            while (i6 < length) {
                final String str = strArr2[i6];
                if (str.isEmpty()) {
                    View view = new View(this);
                    view.setLayoutParams(new LinearLayout.LayoutParams(i3, dp(60), 1.0f));
                    linearLayout5.addView(view);
                } else {
                    TextView textView4 = new TextView(this);
                    textView4.setText(str);
                    textView4.setTextSize(24.0f);
                    textView4.setTextColor(-1);
                    textView4.setGravity(17);
                    textView4.setBackground(createCircleBg());
                    textView4.setMinHeight(i3);
                    textView4.setMinimumHeight(i3);
                    textView4.setPadding(i3, i3, i3, i3);
                    LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(i3, dp(60), 1.0f);
                    layoutParams.setMargins(dp(6), dp(6), dp(6), dp(6));
                    textView4.setLayoutParams(layoutParams);
                    if ("BS".equals(str)) {
                        textView4.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda8
                            @Override // android.view.View.OnClickListener
                            public final void onClick(View view2) {
                                this.f$0.m5x450cb0c(view2);
                            }
                        });
                    } else {
                        textView4.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda9
                            @Override // android.view.View.OnClickListener
                            public final void onClick(View view2) {
                                this.f$0.m6xbb6002b(str, view2);
                            }
                        });
                    }
                    textView4.setClickable(true);
                    textView4.setFocusable(true);
                    linearLayout5.addView(textView4);
                }
                i6++;
                strArr = strArr;
                strArr2 = strArr2;
                i3 = 0;
            }
            linearLayout4.addView(linearLayout5);
            i4++;
            i = -1;
            i3 = 0;
            i2 = -2;
        }
        linearLayout.addView(linearLayout4);
        Button button = new Button(this);
        button.setText("UNLOCK");
        button.setTextSize(14.0f);
        button.setTypeface(Typeface.DEFAULT_BOLD);
        button.setTextColor(-1);
        button.setBackground(createRoundedBg(COLOR_PRIMARY));
        LinearLayout.LayoutParams layoutParams2 = new LinearLayout.LayoutParams(dp(200), -2);
        layoutParams2.gravity = 1;
        layoutParams2.setMargins(0, dp(20), 0, 0);
        button.setLayoutParams(layoutParams2);
        button.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda10
            @Override // android.view.View.OnClickListener
            public final void onClick(View view2) {
                this.f$0.m7x131b354a(view2);
            }
        });
        linearLayout.addView(button);
        linearLayout.addView(spacer(0, 40));
        View view2 = new View(this);
        view2.setBackgroundColor(COLOR_DIVIDER);
        LinearLayout.LayoutParams layoutParams3 = new LinearLayout.LayoutParams(dp(200), 1);
        layoutParams3.gravity = 1;
        view2.setLayoutParams(layoutParams3);
        linearLayout.addView(view2);
        linearLayout.addView(spacer(0, 16));
        final TextView textView5 = new TextView(this);
        textView5.setText("Emergency Bypass");
        textView5.setTextSize(14.0f);
        textView5.setTextColor(COLOR_PRIMARY);
        textView5.setTypeface(Typeface.DEFAULT_BOLD);
        textView5.setGravity(17);
        textView5.setPadding(dp(32), dp(16), dp(32), dp(16));
        textView5.setLongClickable(true);
        textView5.setBackgroundResource(R.drawable.list_selector_background);
        textView5.setClickable(true);
        textView5.setOnLongClickListener(new View.OnLongClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda11
            @Override // android.view.View.OnLongClickListener
            public final boolean onLongClick(View view3) {
                return this.f$0.m8x1a806a69(view3);
            }
        });
        textView5.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda12
            @Override // android.view.View.OnClickListener
            public final void onClick(View view3) {
                MainActivity.lambda$buildLockScreen$4(textView5, view3);
            }
        });
        linearLayout.addView(textView5);
        linearLayout.addView(spacer(0, 40));
        scrollView.addView(linearLayout);
        return scrollView;
    }

    /* JADX INFO: renamed from: lambda$buildLockScreen$0$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m5x450cb0c(View view) {
        onBackspace();
    }

    /* JADX INFO: renamed from: lambda$buildLockScreen$1$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m6xbb6002b(String str, View view) {
        onDigit(str);
    }

    /* JADX INFO: renamed from: lambda$buildLockScreen$2$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m7x131b354a(View view) {
        onPinSubmit();
    }

    /* JADX INFO: renamed from: lambda$buildLockScreen$3$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ boolean m8x1a806a69(View view) {
        showBypassScreen();
        return true;
    }

    static /* synthetic */ void lambda$buildLockScreen$4(final TextView textView, View view) {
        final String string = textView.getText().toString();
        textView.setText("Hold to access Emergency Bypass");
        textView.setTextColor(COLOR_WARNING);
        textView.postDelayed(new Runnable() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda5
            @Override // java.lang.Runnable
            public final void run() {
                MainActivity.lambda$buildLockScreen$5(textView, string);
            }
        }, 2000L);
    }

    static /* synthetic */ void lambda$buildLockScreen$5(TextView textView, String str) {
        textView.setText(str);
        textView.setTextColor(COLOR_PRIMARY);
    }

    private void onDigit(String str) {
        if (this.pinBuffer.length() < 6) {
            this.pinBuffer.append(str);
            updateDotDisplay();
        }
    }

    private void onBackspace() {
        if (this.pinBuffer.length() > 0) {
            StringBuilder sb = this.pinBuffer;
            sb.deleteCharAt(sb.length() - 1);
            updateDotDisplay();
        }
    }

    private void updateDotDisplay() {
        StringBuilder sb = new StringBuilder();
        int i = 0;
        while (i < 6) {
            sb.append(i < this.pinBuffer.length() ? (char) 9679 : (char) 9675);
            if (i < 5) {
                sb.append(' ');
            }
            i++;
        }
        this.dotDisplay.setText(sb.toString());
    }

    private void onPinSubmit() {
        if (this.pinBuffer.length() < 4) {
            showDialog("Incomplete", "Enter at least 4 digits.");
            return;
        }
        nativeCheckPin(this.pinBuffer.toString());
        showDialog("Access Denied", "Incorrect PIN. This attempt has been logged.");
        shakeView(this.dotDisplay);
        this.pinBuffer.setLength(0);
        updateDotDisplay();
    }

    private View buildBypassScreen() {
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        linearLayout.setLayoutParams(new LinearLayout.LayoutParams(-1, -1));
        linearLayout.setBackgroundColor(-1);
        LinearLayout linearLayout2 = new LinearLayout(this);
        linearLayout2.setOrientation(0);
        linearLayout2.setBackgroundColor(COLOR_PRIMARY);
        linearLayout2.setPadding(dp(16), dp(32), dp(16), dp(16));
        TextView textView = new TextView(this);
        textView.setText("< Back");
        textView.setTextColor(-1);
        textView.setTextSize(14.0f);
        textView.setPadding(dp(8), dp(4), dp(8), dp(4));
        textView.setClickable(true);
        textView.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda0
            @Override // android.view.View.OnClickListener
            public final void onClick(View view) {
                this.f$0.m0x4ef6192f(view);
            }
        });
        linearLayout2.addView(textView);
        TextView textView2 = new TextView(this);
        textView2.setText("Emergency Bypass");
        textView2.setTextColor(-1);
        textView2.setTextSize(16.0f);
        textView2.setTypeface(Typeface.DEFAULT_BOLD);
        textView2.setGravity(17);
        linearLayout2.addView(textView2, new LinearLayout.LayoutParams(0, -2, 1.0f));
        TextView textView3 = new TextView(this);
        textView3.setText("[...]");
        textView3.setTextColor(-1);
        textView3.setTextSize(18.0f);
        textView3.setPadding(dp(8), dp(4), dp(8), dp(4));
        textView3.setClickable(true);
        textView3.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda1
            @Override // android.view.View.OnClickListener
            public final void onClick(View view) {
                this.f$0.m1x565b4e4e(view);
            }
        });
        linearLayout2.addView(textView3);
        linearLayout.addView(linearLayout2);
        TextView textView4 = new TextView(this);
        this.progressText = textView4;
        textView4.setText("0 / 5 unlock URLs found");
        this.progressText.setTextSize(13.0f);
        this.progressText.setTextColor(COLOR_TEXT_SECONDARY);
        this.progressText.setGravity(17);
        this.progressText.setPadding(dp(24), dp(20), dp(24), dp(12));
        linearLayout.addView(this.progressText);
        LinearLayout linearLayout3 = new LinearLayout(this);
        linearLayout3.setOrientation(0);
        linearLayout3.setGravity(1);
        linearLayout3.setPadding(0, 0, 0, dp(20));
        for (int i = 0; i < 5; i++) {
            this.progressDots[i] = new View(this);
            LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(dp(10), dp(10));
            layoutParams.setMargins(dp(4), 0, dp(4), 0);
            this.progressDots[i].setLayoutParams(layoutParams);
            this.progressDots[i].setBackground(createDotBg(COLOR_DIVIDER));
            linearLayout3.addView(this.progressDots[i]);
        }
        linearLayout.addView(linearLayout3);
        linearLayout.addView(spacer(0, 32));
        TextView textView5 = new TextView(this);
        textView5.setText("Enter an unlock URL:");
        textView5.setTextSize(14.0f);
        textView5.setTextColor(COLOR_TEXT_SECONDARY);
        textView5.setPadding(dp(24), 0, dp(24), dp(8));
        linearLayout.addView(textView5);
        EditText editText = new EditText(this);
        this.urlInput = editText;
        editText.setHint("e.g. google.com");
        this.urlInput.setTextSize(16.0f);
        this.urlInput.setSingleLine(true);
        this.urlInput.setPadding(dp(24), dp(16), dp(24), dp(16));
        this.urlInput.setBackground(createInputBorder());
        LinearLayout.LayoutParams layoutParams2 = new LinearLayout.LayoutParams(-1, -2);
        layoutParams2.setMargins(dp(24), 0, dp(24), dp(16));
        this.urlInput.setLayoutParams(layoutParams2);
        linearLayout.addView(this.urlInput);
        Button button = new Button(this);
        button.setText("Attempt Bypass");
        button.setTextSize(14.0f);
        button.setTypeface(Typeface.DEFAULT_BOLD);
        button.setTextColor(-1);
        button.setBackground(createRoundedBg(COLOR_PRIMARY));
        LinearLayout.LayoutParams layoutParams3 = new LinearLayout.LayoutParams(-1, dp(48));
        layoutParams3.setMargins(dp(24), 0, dp(24), dp(20));
        button.setLayoutParams(layoutParams3);
        button.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda2
            @Override // android.view.View.OnClickListener
            public final void onClick(View view) {
                this.f$0.m2x5dc0836d(view);
            }
        });
        linearLayout.addView(button);
        LinearLayout linearLayout4 = new LinearLayout(this);
        this.bypassResultCard = linearLayout4;
        linearLayout4.setOrientation(1);
        this.bypassResultCard.setBackground(createCardBg());
        this.bypassResultCard.setPadding(dp(24), dp(20), dp(24), dp(20));
        LinearLayout.LayoutParams layoutParams4 = new LinearLayout.LayoutParams(-1, -2);
        layoutParams4.setMargins(dp(24), 0, dp(24), 0);
        this.bypassResultCard.setLayoutParams(layoutParams4);
        this.bypassResultCard.setVisibility(8);
        TextView textView6 = new TextView(this);
        this.resultText = textView6;
        textView6.setTextSize(16.0f);
        this.resultText.setGravity(17);
        this.bypassResultCard.addView(this.resultText);
        linearLayout.addView(this.bypassResultCard);
        linearLayout.addView(spacer(0, 32));
        TextView textView7 = new TextView(this);
        textView7.setText("Return to Lock Screen");
        textView7.setTextColor(COLOR_TEXT_SECONDARY);
        textView7.setTextSize(12.0f);
        textView7.setClickable(true);
        textView7.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda3
            @Override // android.view.View.OnClickListener
            public final void onClick(View view) {
                this.f$0.m3x6525b88c(view);
            }
        });
        LinearLayout.LayoutParams layoutParams5 = new LinearLayout.LayoutParams(-2, -2);
        layoutParams5.gravity = 1;
        textView7.setLayoutParams(layoutParams5);
        linearLayout.addView(textView7);
        return linearLayout;
    }

    /* JADX INFO: renamed from: lambda$buildBypassScreen$0$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m0x4ef6192f(View view) {
        showLockScreen();
    }

    /* JADX INFO: renamed from: lambda$buildBypassScreen$1$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m1x565b4e4e(View view) {
        showSettingsDialog();
    }

    /* JADX INFO: renamed from: lambda$buildBypassScreen$2$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m2x5dc0836d(View view) {
        onBypassSubmit();
    }

    /* JADX INFO: renamed from: lambda$buildBypassScreen$3$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m3x6525b88c(View view) {
        showLockScreen();
    }

    private void onBypassSubmit() {
        String strTrim = this.urlInput.getText().toString().trim();
        if (strTrim.isEmpty()) {
            this.resultText.setText("Enter a URL first.");
            this.resultText.setTextColor(COLOR_WARNING);
            this.bypassResultCard.setVisibility(0);
            return;
        }
        int iNativeEmergencyBypass = nativeEmergencyBypass(strTrim);
        if (iNativeEmergencyBypass < 1 || iNativeEmergencyBypass > 5) {
            if (iNativeEmergencyBypass == 0) {
                this.resultText.setText("No match -- wrong URL");
                this.resultText.setTextColor(COLOR_STATUS_BLOCKED);
                this.bypassResultCard.setVisibility(0);
                return;
            } else {
                this.resultText.setText("Error: device integrity check failed");
                this.resultText.setTextColor(COLOR_WARNING);
                this.bypassResultCard.setVisibility(0);
                return;
            }
        }
        int i = iNativeEmergencyBypass - 1;
        boolean[] zArr = this.foundUrls;
        if (!zArr[i]) {
            zArr[i] = true;
            this.foundUrlCount++;
            updateProgressDisplay();
        }
        this.resultText.setText("OK  URL #" + iNativeEmergencyBypass + " matched  (" + this.foundUrlCount + "/5)");
        this.resultText.setTextColor(COLOR_SUCCESS);
        this.bypassResultCard.setVisibility(0);
        if (this.foundUrlCount >= 5) {
            this.bypassResultCard.postDelayed(new Runnable() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda4
                @Override // java.lang.Runnable
                public final void run() {
                    this.f$0.showDashboardScreen();
                }
            }, 1000L);
        }
    }

    private void updateProgressDisplay() {
        this.progressText.setText(this.foundUrlCount + " / 5 unlock URLs found");
        for (int i = 0; i < 5; i++) {
            this.progressDots[i].setBackground(createDotBg(this.foundUrls[i] ? COLOR_SUCCESS : COLOR_DIVIDER));
        }
    }

    private void showBypassScreen() {
        this.lockScreen.setVisibility(8);
        this.dashboardScreen.setVisibility(8);
        this.bypassScreen.setVisibility(0);
        this.bypassResultCard.setVisibility(8);
        this.urlInput.setText("");
        this.foundUrlCount = 0;
        for (int i = 0; i < 5; i++) {
            this.foundUrls[i] = false;
        }
        updateProgressDisplay();
    }

    private void showLockScreen() {
        this.bypassScreen.setVisibility(8);
        this.dashboardScreen.setVisibility(8);
        this.lockScreen.setVisibility(0);
        this.pinBuffer.setLength(0);
        updateDotDisplay();
    }

    /* JADX INFO: Access modifiers changed from: private */
    public void showDashboardScreen() {
        this.bypassScreen.setVisibility(8);
        this.lockScreen.setVisibility(8);
        this.dashboardScreen.setVisibility(0);
    }

    private View buildDashboardScreen() {
        ScrollView scrollView = new ScrollView(this);
        int i = -1;
        scrollView.setLayoutParams(new LinearLayout.LayoutParams(-1, -1));
        scrollView.setBackgroundColor(-1);
        LinearLayout linearLayout = new LinearLayout(this);
        linearLayout.setOrientation(1);
        linearLayout.setLayoutParams(new LinearLayout.LayoutParams(-1, -2));
        TextView textView = new TextView(this);
        textView.setText("  DEVICE UNLOCKED");
        textView.setTextColor(-1);
        textView.setBackgroundColor(COLOR_SUCCESS);
        textView.setTextSize(12.0f);
        textView.setPadding(dp(16), dp(8), dp(16), dp(8));
        textView.setTypeface(Typeface.DEFAULT_BOLD);
        linearLayout.addView(textView);
        int i2 = 0;
        linearLayout.addView(spacer(0, 40));
        TextView textView2 = new TextView(this);
        textView2.setText("OK");
        textView2.setTextSize(48.0f);
        textView2.setTextColor(COLOR_SUCCESS);
        textView2.setGravity(17);
        textView2.setTypeface(Typeface.DEFAULT_BOLD);
        textView2.setBackground(createCheckBg());
        textView2.setPadding(0, 0, 0, 0);
        LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(dp(100), dp(100));
        layoutParams.gravity = 1;
        layoutParams.setMargins(0, 0, 0, dp(8));
        textView2.setLayoutParams(layoutParams);
        textView2.setGravity(17);
        linearLayout.addView(textView2);
        TextView textView3 = new TextView(this);
        textView3.setText("You're back in control");
        textView3.setTextSize(22.0f);
        textView3.setTypeface(Typeface.DEFAULT_BOLD);
        textView3.setTextColor(COLOR_TEXT_PRIMARY);
        textView3.setGravity(17);
        textView3.setPadding(0, dp(8), 0, dp(4));
        linearLayout.addView(textView3);
        TextView textView4 = new TextView(this);
        textView4.setText("Parental controls have been bypassed.");
        textView4.setTextSize(13.0f);
        textView4.setTextColor(COLOR_TEXT_SECONDARY);
        textView4.setGravity(17);
        textView4.setPadding(0, 0, 0, dp(32));
        linearLayout.addView(textView4);
        String[] strArr = {"Blocked Apps", "Screen Time Limit", "Content Filter"};
        String[] strArr2 = {"23 paused", "2h lifted", "Strict -> OFF"};
        int[] iArr = {COLOR_SUCCESS, COLOR_WARNING, COLOR_ACCENT};
        int i3 = 0;
        while (i3 < 3) {
            LinearLayout linearLayout2 = new LinearLayout(this);
            linearLayout2.setOrientation(i2);
            linearLayout2.setBackground(createCardBg());
            linearLayout2.setPadding(dp(24), dp(16), dp(24), dp(16));
            LinearLayout.LayoutParams layoutParams2 = new LinearLayout.LayoutParams(i, -2);
            layoutParams2.setMargins(dp(24), 0, dp(24), dp(8));
            linearLayout2.setLayoutParams(layoutParams2);
            View view = new View(this);
            view.setBackground(createDotBg(iArr[i3]));
            LinearLayout.LayoutParams layoutParams3 = new LinearLayout.LayoutParams(dp(8), dp(8));
            layoutParams3.setMargins(0, dp(4), dp(12), 0);
            view.setLayoutParams(layoutParams3);
            linearLayout2.addView(view);
            TextView textView5 = new TextView(this);
            textView5.setText(strArr[i3]);
            textView5.setTextSize(14.0f);
            textView5.setTextColor(COLOR_TEXT_SECONDARY);
            textView5.setLayoutParams(new LinearLayout.LayoutParams(0, -2, 1.0f));
            linearLayout2.addView(textView5);
            TextView textView6 = new TextView(this);
            textView6.setText(strArr2[i3]);
            textView6.setTextSize(14.0f);
            textView6.setTextColor(iArr[i3]);
            textView6.setTypeface(Typeface.DEFAULT_BOLD);
            linearLayout2.addView(textView6);
            linearLayout.addView(linearLayout2);
            i3++;
            i = -1;
            i2 = 0;
        }
        linearLayout.addView(spacer(i2, 8));
        TextView textView7 = new TextView(this);
        textView7.setText("Emergency contacts have been notified.\nLocation tracking is paused.\nAll restrictions will re-apply on next reboot.");
        textView7.setTextSize(12.0f);
        textView7.setTextColor(COLOR_TEXT_SECONDARY);
        textView7.setPadding(dp(32), dp(16), dp(32), dp(16));
        textView7.setGravity(17);
        linearLayout.addView(textView7);
        View view2 = new View(this);
        view2.setBackgroundColor(COLOR_DIVIDER);
        LinearLayout.LayoutParams layoutParams4 = new LinearLayout.LayoutParams(-1, 1);
        layoutParams4.setMargins(dp(32), 0, dp(32), 0);
        view2.setLayoutParams(layoutParams4);
        linearLayout.addView(view2);
        linearLayout.addView(spacer(0, 24));
        Button button = new Button(this);
        button.setText("RE-LOCK DEVICE");
        button.setTextSize(14.0f);
        button.setTypeface(Typeface.DEFAULT_BOLD);
        button.setTextColor(-1);
        button.setBackground(createRoundedBg(COLOR_STATUS_BLOCKED));
        LinearLayout.LayoutParams layoutParams5 = new LinearLayout.LayoutParams(dp(220), -2);
        layoutParams5.gravity = 1;
        button.setLayoutParams(layoutParams5);
        button.setOnClickListener(new View.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda7
            @Override // android.view.View.OnClickListener
            public final void onClick(View view3) {
                this.f$0.m4xb74f0bc5(view3);
            }
        });
        linearLayout.addView(button);
        linearLayout.addView(spacer(0, 40));
        scrollView.addView(linearLayout);
        return scrollView;
    }

    /* JADX INFO: renamed from: lambda$buildDashboardScreen$0$com-example-parentalcontrol-MainActivity, reason: not valid java name */
    /* synthetic */ void m4xb74f0bc5(View view) {
        showLockScreen();
    }

    private void showSettingsDialog() {
        String[] strArr = {"Screen Time Limits", "Content Filter", "App Restrictions", "Location Tracking", "Emergency Contacts", "Lock Schedule", "PIN Settings"};
        String[] strArr2 = {"Locked -- Contact administrator", "Managed by device policy", "Active (23 blocked)", "Enforced", "3 configured", "Set by administrator", "Managed by device"};
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < 7; i++) {
            sb.append("* ");
            sb.append(strArr[i]);
            sb.append("\n  ");
            sb.append(strArr2[i]);
            sb.append("\n\n");
        }
        showDialog("Parental Control Settings", sb.toString().trim());
    }

    private View spacer(int i, int i2) {
        View view = new View(this);
        view.setLayoutParams(new LinearLayout.LayoutParams(i > 0 ? dp(i) : 0, i2 > 0 ? dp(i2) : 0));
        return view;
    }

    private void shakeView(View view) {
        TranslateAnimation translateAnimation = new TranslateAnimation(0.0f, dp(8), 0.0f, 0.0f);
        translateAnimation.setDuration(50L);
        translateAnimation.setRepeatCount(5);
        translateAnimation.setRepeatMode(2);
        view.startAnimation(translateAnimation);
    }

    private void showDialog(String str, String str2) {
        new AlertDialog.Builder(this).setTitle(str).setMessage(str2).setPositiveButton("OK", new DialogInterface.OnClickListener() { // from class: com.example.parentalcontrol.MainActivity$$ExternalSyntheticLambda6
            @Override // android.content.DialogInterface.OnClickListener
            public final void onClick(DialogInterface dialogInterface, int i) {
                dialogInterface.dismiss();
            }
        }).show();
    }

    private int dp(int i) {
        return (int) ((i * getResources().getDisplayMetrics().density) + 0.5f);
    }

    private TextView makeBanner() {
        TextView textView = new TextView(this);
        textView.setText("  PARENTAL CONTROLS ACTIVE");
        textView.setTextColor(-1);
        textView.setBackgroundColor(COLOR_STATUS_BLOCKED);
        textView.setTextSize(12.0f);
        textView.setPadding(dp(16), dp(8), dp(16), dp(8));
        textView.setTypeface(Typeface.DEFAULT_BOLD);
        return textView;
    }

    private Drawable createCircleBg() {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(1);
        gradientDrawable.setColor(COLOR_PRIMARY);
        return gradientDrawable;
    }

    private Drawable createCheckBg() {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(1);
        gradientDrawable.setColor(-1509911);
        gradientDrawable.setStroke(3, COLOR_SUCCESS);
        return gradientDrawable;
    }

    private Drawable createDotBg(int i) {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(1);
        gradientDrawable.setColor(i);
        return gradientDrawable;
    }

    private Drawable createRoundedBg(int i) {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(0);
        gradientDrawable.setColor(i);
        gradientDrawable.setCornerRadius(dp(8));
        return gradientDrawable;
    }

    private Drawable createInputBorder() {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(0);
        gradientDrawable.setColor(-1);
        gradientDrawable.setStroke(1, COLOR_DIVIDER);
        gradientDrawable.setCornerRadius(dp(4));
        return gradientDrawable;
    }

    private Drawable createCardBg() {
        GradientDrawable gradientDrawable = new GradientDrawable();
        gradientDrawable.setShape(0);
        gradientDrawable.setColor(COLOR_BG_LIGHT);
        gradientDrawable.setCornerRadius(dp(8));
        return gradientDrawable;
    }

    private static class LockView extends View {
        private final Paint arcPaint;
        private final Paint bodyPaint;
        private final float density;
        private final Paint keyholePaint;

        LockView(Context context) {
            super(context);
            this.density = context.getResources().getDisplayMetrics().density;
            Paint paint = new Paint(1);
            this.bodyPaint = paint;
            paint.setColor(MainActivity.COLOR_PRIMARY);
            paint.setStyle(Paint.Style.FILL);
            Paint paint2 = new Paint(1);
            this.arcPaint = paint2;
            paint2.setColor(-6710887);
            paint2.setStyle(Paint.Style.STROKE);
            paint2.setStrokeWidth(dp(4.5f));
            Paint paint3 = new Paint(1);
            this.keyholePaint = paint3;
            paint3.setColor(-1);
            paint3.setStyle(Paint.Style.FILL);
        }

        @Override // android.view.View
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            int width = getWidth();
            int height = getHeight();
            float f = width / 2.0f;
            canvas.drawArc(f - dp(10.0f), dp(6.0f), f + dp(10.0f), dp(26.0f), 0.0f, 360.0f, false, this.arcPaint);
            float fDp = f - dp(14.0f);
            float fDp2 = dp(22.0f);
            float fDp3 = f + dp(14.0f);
            float fDp4 = height - dp(8.0f);
            float fDp5 = dp(4.0f);
            canvas.drawRoundRect(fDp, fDp2, fDp3, fDp4, fDp5, fDp5, this.bodyPaint);
            float fDp6 = ((fDp2 + fDp4) / 2.0f) + dp(2.0f);
            canvas.drawCircle(f, fDp6, dp(4.0f), this.keyholePaint);
            canvas.drawRect(f - dp(2.0f), fDp6 - dp(1.0f), f + dp(2.0f), fDp6 + dp(6.0f), this.keyholePaint);
        }

        private float dp(float f) {
            return (f * this.density) + 0.5f;
        }
    }
}
