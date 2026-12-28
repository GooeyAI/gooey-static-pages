<section class="section" id="labs" aria-labelledby="labs-title">
        <div class="container lab">
          <div class="lab-head-row">
            <div class="sec-head">
              <h2 id="labs-title">{{labs_title}}</h2>
              <p>Labs whose models run in our Amharic leaderboard.</p>
            </div>
            <div class="carousel-controls" id="labControls" hidden>
              <span class="carousel-count" aria-live="polite">1 of 1</span>
              <button type="button" class="carousel-btn prev" aria-label="Previous lab"><img src="assets/kinyarwanda/icon-chevron-right-16.svg" alt="" width="16" height="16" /></button>
              <button type="button" class="carousel-btn next" aria-label="Next lab"><img src="assets/kinyarwanda/icon-chevron-right-16.svg" alt="" width="16" height="16" /></button>
            </div>
          </div>
          <div class="carousel" id="labCarousel">
            <article class="lab-slide">
              <div class="lab-about">
                <div class="lab-top">
                  <span class="lab-tile"><img src="assets/kinyarwanda/logo-intron.svg" alt="" width="36" height="36" /></span>
                  <img class="lab-map" src="assets/kinyarwanda/map-africa-nigeria.svg" alt="" width="352" height="495" />
                </div>
                <div class="lab-id">
                  <h3>Intron</h3>
                  <span class="lab-country"><a class="site-link" href="https://intron.io/" target="_blank" rel="noopener noreferrer">intron.io<img src="assets/kinyarwanda/icon-arrow-ur.svg" alt="" width="12" height="12" /></a></span>
                </div>
                <p class="lab-blurb">Speech recognition and text to speech for African languages.</p>
                <a class="lab-btn" href="https://gooey.ai/new/?text=Build+Amharic+WhatsApp+bot+with+Intron" data-cta="language-intron-card" target="_blank" rel="noopener noreferrer">Build agent with Intron</a>
              </div>
              <div class="lab-points">
                  <div class="lab-point"><span class="lab-icon"><img src="assets/kinyarwanda/icon-language.svg" alt="" width="14" height="14" /></span><div><strong>Language switching</strong><span>Handles several languages in one model</span></div></div>
                  <div class="lab-point"><span class="lab-icon"><img src="assets/kinyarwanda/icon-globe.svg" alt="" width="14" height="14" /></span><div><strong>57 languages</strong><span>500+ accents, from Kinyarwanda to Zulu</span></div></div>
                  <div class="lab-point"><span class="lab-icon"><img src="assets/kinyarwanda/icon-mic-legend.svg" alt="" width="14" height="14" /></span><div><strong>Live speech in and out</strong><span>Streaming recognition and text to speech</span></div></div>
                  <div class="lab-point"><span class="lab-icon"><img src="assets/kinyarwanda/icon-lock.svg" alt="" width="14" height="14" /></span><div><strong>Can run offline</strong><span>Sahara v2 served 2,000+ clinic consultations</span></div></div>
                  <div class="lab-point"><span class="lab-icon"><img src="assets/kinyarwanda/icon-landmark.svg" alt="" width="14" height="14" /></span><div><strong>Proven in Rwanda</strong><span>Irembo piloted it on 10,000+ requests</span></div></div>
              </div>
              <div class="lab-rank">
                <div class="lab-rank-head"><span>Word error rate</span><span>{{lab_wer}}</span></div>
                <div class="lab-rank-head"><span>In our leaderboard</span><span>{{lab_chains}}</span></div>
                <ul id="labRank"></ul>
                <div class="lab-rank-key"><span><i class="sw sov"></i>Sovereign-deployable</span><span><i class="sw"></i>Private API</span></div>
              </div>
            </article>
            <div class="carousel-dots" hidden></div>
          </div>
        </div>
      </section>
