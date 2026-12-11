function desc_s = f_SQUASHINESS( x_v, y_v, sr_hz, desc_s )

  %% desc_s = f_SQUASHINESS( x_v, y_v, sr_hz, desc_s )
  %   
  %   Squashiness descriptors. 
  %   - predict the compression gain, y = g*x, 
  %   - apply the gain to x: xg = g*x, 
  %   - compute the residual: r = y-xg
  %   
  %   Squashiness related descriptors: 
  %   - cosine distance between: ( x_db, g_db )
  %   - residual energy 
  %   - standard deviation of g. 
  %
  %   Remark: 
  %   - x_v, and y_v must be corrected. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  squash   = bourache.f_import( @Squashidesc ); 
  if ~exist( 'desc_s', 'var' ) 
    desc_s = struct( );
  end
  

  % define the rms function
  f_rms = @(x) db( sum( x.^2 ) / sum( y_v.^2 ) );   
  
  % Test for some values of tau
  for tau_ms = [ 1, 2, 5, 10 ];
    
    % Parameters
    param_s.win_opt_k = 'asym';   % 'ar'
    param_s.tau_ms    = tau_ms;   
    param_s.filt_siz_ms   = tau_ms;   
    param_s.filt_neg_siz_ms   = tau_ms;
  
    
    % Decompression: 
    % - gain estimation
    % - and compressor cancelation
    [ xg_v, g_v ] = squash.f_decomp( x_v,  y_v,  sr_hz, param_s );   
    
    % Get the residual
    r_v = y_v - xg_v; 
    
    % Normalisation
    xn_db_v = db(x_v) - mean( db(x_v) ); 
    gn_db_v = db(g_v) - mean( db(g_v)  ); 
    
    
    % Descriptors: 
    cos_xg = sum( xn_db_v .* gn_db_v ) / (norm(xn_db_v) * norm(gn_db_v) );
    res_db = f_rms( r_v ); 
    gdb_std = std( db( g_v/ mean( g_v ) ) ); 
    
    
    % if cos_xg < 1e-5, cos_xg = 0; end
    if res_db < -200, res_db = -Inf; end
    % if gdb_std < -200, gdb_std = -Inf; end
    
    desc_s.(sprintf( 'cos_xg_%02ims',     tau_ms))  = cos_xg;       
    desc_s.(sprintf( 'cos_xg_db_%02ims',  tau_ms))  = db(cos_xg);
    desc_s.(sprintf( 'res_db_%02ims',     tau_ms))  = res_db;
    desc_s.(sprintf( 'gdb_std_%02ims',    tau_ms))  = gdb_std;
  end