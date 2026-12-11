function desc_s = fp_filterdesc( x_v, filter_s, desc_s )

  %% desc_s = fp_filterdesc( x_v, filter_s, desc_s )
  %   
  %   Descriptor on the filter. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   

  if ~exist( 'desc_s', 'var' ) 
    desc_s = struct( );
  end  
    
  % Filtering of x: 
  xh_v      = filter( filter_s.b_v, filter_s.a_v, x_v );
  
  fh_rmse   = @(x) sqrt( mean( (x).^2 ) ); 
  
  % Normalisation to remove the "global" gain. 
  xh_v = xh_v ./ fh_rmse( xh_v ) .* fh_rmse( x_v ); 

  hrmse_db = db( fh_rmse( x_v-xh_v ) / fh_rmse( x_v ) ); 
  desc_s.h_rmse_db = hrmse_db; 
  
  %{
    mel_v = F_melScale( filter_s.fhz_v ); 

    H = filter_s.Habs_v(:);  
    H = H / ( mean( H ) );  
    f = mel_v(:);

    W   = sum(H);
    Hmu_mel       = sum(H .* f) / W;
    Hsigma2_mel   = sum(H .* (f - Hmu_mel).^2) / W;  
    Hsigma_mel    = sqrt(Hsigma2_mel);  
    Hskew_mel     = sum(H .* (f - Hmu_mel).^3) / (W * Hsigma_mel^3);
    Hkurt_mel     = sum(H .* (f - Hmu_mel).^4) / (W * Hsigma_mel^4);

    n_bands = 4; 
    dmel    = max( mel_v ) / (n_bands);
    lim_v   = 0:dmel:max( mel_v );  
    for ib = 1:n_bands
      desc_s.( sprintf( 'H_sband_%i_db', ib ) ) = ...
        db( sqrt( mean( H( mel_v>=lim_v(ib) & mel_v<lim_v(ib+1) ).^2 ) ) );    
    end

    m     = mel_v';   
    H_u   = interp1(m, (H), linspace(m(1), m(end), numel(m)));
    Hsigma_db = ( std(H_u) );

    thetas_v  = pi* mel_v / max(mel_v); 
    Hmfcc_v   = mfcc( H, thetas_v );   

    desc_s.H_std_a    = Hsigma_db; 
    desc_s.H_mu_mel   = Hmu_mel; 
    desc_s.H_std_mel  = Hsigma_mel; 
    desc_s.H_skew_mel = Hskew_mel; 
    desc_s.H_kurt_mel = Hkurt_mel; 
  %}
end
