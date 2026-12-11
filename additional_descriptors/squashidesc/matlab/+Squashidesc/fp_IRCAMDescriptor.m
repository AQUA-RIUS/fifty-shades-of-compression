function desc_s = fp_IRCAMDescriptor( y_v, sr_hz, desc_s )

  %% desc_s = fp_IRCAMDescriptor( y_v, sr_hz, desc_s )
  %   
  %   Get the IRCAM descriptors... 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %   
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  if ~exist( 'desc_s', 'var' ) 
    desc_s = struct( );
  end

  signal_s.signal_v = y_v; 
  signal_s.sampleRate_hz = sr_hz;
  persistent idesc_o; 
  if isempty( idesc_o )
    idesc_o = C_ircamdescriptor(); 
  end  
  data_o = idesc_o.M_call( signal_s ); 
  idesc_o.M_clean()
  
  n_desc = length( data_o.featDimName_c ); 
  for idesc = 1:n_desc
    ircamdesc_name_k = data_o.featDimName_c{idesc}; 
    newdesc_name_k   = [ 'ircamdesc_', ircamdesc_name_k ]; 
    desc_s.( newdesc_name_k ) = data_o.feat_m( idesc ); 
  end
end
